"""Vector database interface and implementations."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import chromadb
from chromadb.config import Settings


class VectorDB(ABC):
    """Abstract base class for vector databases."""

    @abstractmethod
    def add(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Add vectors to the database."""
        pass

    @abstractmethod
    def query(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[str, float, str, Dict[str, Any]]]:
        """
        Query the database.

        Returns:
            List of (id, distance, document, metadata) tuples
        """
        pass

    @abstractmethod
    def delete(self, ids: List[str]) -> None:
        """Delete vectors by IDs."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all vectors."""
        pass

    @abstractmethod
    def count(self) -> int:
        """Get number of vectors."""
        pass


class ChromaDBBackend(VectorDB):
    """ChromaDB implementation of vector database."""

    def __init__(
        self,
        collection_name: str = "atlas_knowledge",
        persist_directory: Optional[Path] = None,
    ) -> None:
        """
        Initialize ChromaDB backend.

        Args:
            collection_name: Name of the collection
            persist_directory: Directory for persistent storage (None for in-memory)
        """
        self.collection_name = collection_name

        if persist_directory:
            persist_directory.mkdir(parents=True, exist_ok=True)
            self.client = chromadb.PersistentClient(
                path=str(persist_directory),
                settings=Settings(anonymized_telemetry=False),
            )
        else:
            self.client = chromadb.Client(
                settings=Settings(anonymized_telemetry=False)
            )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Add vectors to the database."""
        if metadatas is None:
            metadatas = [{} for _ in ids]

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def query(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[str, float, str, Dict[str, Any]]]:
        """Query the database."""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter,
            include=["documents", "metadatas", "distances"],
        )

        # Format results
        output = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                doc_id = results["ids"][0][i]
                distance = results["distances"][0][i] if results["distances"] else 0.0
                document = results["documents"][0][i] if results["documents"] else ""
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                output.append((doc_id, distance, document, metadata))

        return output

    def delete(self, ids: List[str]) -> None:
        """Delete vectors by IDs."""
        self.collection.delete(ids=ids)

    def clear(self) -> None:
        """Clear all vectors."""
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def count(self) -> int:
        """Get number of vectors."""
        return self.collection.count()


class InMemoryVectorDB(VectorDB):
    """Simple in-memory vector database (fallback)."""

    def __init__(self) -> None:
        """Initialize in-memory storage."""
        self.vectors: Dict[str, List[float]] = {}
        self.documents: Dict[str, str] = {}
        self.metadatas: Dict[str, Dict[str, Any]] = {}

    def add(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Add vectors to memory."""
        if metadatas is None:
            metadatas = [{} for _ in ids]

        for doc_id, emb, doc, meta in zip(ids, embeddings, documents, metadatas):
            self.vectors[doc_id] = emb
            self.documents[doc_id] = doc
            self.metadatas[doc_id] = meta

    def query(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[str, float, str, Dict[str, Any]]]:
        """Query using cosine similarity."""
        import numpy as np

        results = []
        query_norm = np.linalg.norm(query_embedding)

        for doc_id, emb in self.vectors.items():
            # Apply filter if provided
            if filter:
                meta = self.metadatas.get(doc_id, {})
                if not all(meta.get(k) == v for k, v in filter.items()):
                    continue

            # Compute cosine distance
            emb_norm = np.linalg.norm(emb)
            if emb_norm == 0 or query_norm == 0:
                distance = 1.0
            else:
                similarity = np.dot(query_embedding, emb) / (query_norm * emb_norm)
                distance = 1.0 - similarity

            results.append(
                (doc_id, distance, self.documents[doc_id], self.metadatas[doc_id])
            )

        # Sort by distance and return top_k
        results.sort(key=lambda x: x[1])
        return results[:top_k]

    def delete(self, ids: List[str]) -> None:
        """Delete vectors by IDs."""
        for doc_id in ids:
            self.vectors.pop(doc_id, None)
            self.documents.pop(doc_id, None)
            self.metadatas.pop(doc_id, None)

    def clear(self) -> None:
        """Clear all vectors."""
        self.vectors.clear()
        self.documents.clear()
        self.metadatas.clear()

    def count(self) -> int:
        """Get number of vectors."""
        return len(self.vectors)


def create_vector_db(
    backend: str = "chromadb",
    collection_name: str = "atlas_knowledge",
    persist_directory: Optional[Path] = None,
) -> VectorDB:
    """
    Factory function to create vector database.

    Args:
        backend: Database backend (chromadb, memory)
        collection_name: Collection name
        persist_directory: Persistence path (for chromadb)

    Returns:
        VectorDB instance
    """
    if backend == "chromadb":
        return ChromaDBBackend(collection_name, persist_directory)
    elif backend == "memory":
        return InMemoryVectorDB()
    else:
        raise ValueError(f"Unknown vector DB backend: {backend}")
