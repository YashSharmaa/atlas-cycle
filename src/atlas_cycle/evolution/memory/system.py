"""Integrated memory system combining SPM, TEM, and SKM."""

from typing import Optional

from atlas_cycle.core.config import MemoryConfig
from atlas_cycle.evolution.memory.skm import SemanticKnowledgeMemory
from atlas_cycle.evolution.memory.spm import StrategyProceduralMemory
from atlas_cycle.evolution.memory.tem import TaskEpisodicMemory
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.tools.vector_db import VectorDB, create_vector_db
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class MemorySystem:
    """
    Integrated memory system combining three memory types:
    - SPM: Strategy-Procedural Memory
    - TEM: Task-Episodic Memory
    - SKM: Semantic-Knowledge Memory
    """

    def __init__(
        self,
        embedding_generator: EmbeddingGenerator,
        config: Optional[MemoryConfig] = None,
        vector_db: Optional[VectorDB] = None,
    ) -> None:
        """
        Initialize memory system.

        Args:
            embedding_generator: Embedding generator
            config: Memory configuration
            vector_db: Optional vector database (created if not provided)
        """
        self.config = config or MemoryConfig()
        self.embedding_generator = embedding_generator

        # Create or use provided vector DB
        if vector_db is None:
            if self.config.enabled:
                vector_db = create_vector_db(
                    backend=self.config.backend,
                    collection_name="atlas_memory",
                    persist_directory=self.config.persistence_path if self.config.backend == "chromadb" else None,
                )
            else:
                # Use in-memory fallback if disabled
                from atlas_cycle.tools.vector_db import InMemoryVectorDB
                vector_db = InMemoryVectorDB()

        # Initialize memory subsystems
        self.spm = StrategyProceduralMemory(
            vector_db=vector_db,
            embedding_generator=embedding_generator,
            capacity=self.config.spm_capacity,
        )

        self.tem = TaskEpisodicMemory(
            embedding_generator=embedding_generator,
            capacity=self.config.tem_capacity,
        )

        self.skm = SemanticKnowledgeMemory(
            vector_db=vector_db,
            embedding_generator=embedding_generator,
            novelty_threshold=self.config.skm_novelty_threshold,
        )

        logger.info(
            "MemorySystem initialized",
            enabled=self.config.enabled,
            backend=self.config.backend,
        )

    def clear_all(self) -> None:
        """Clear all memory subsystems."""
        self.spm.clear()
        self.tem.clear()
        self.skm.clear()
        logger.info("All memories cleared")

    def get_stats(self) -> dict:
        """Get statistics about memory usage."""
        return {
            "spm_size": self.spm.size(),
            "tem_size": self.tem.size(),
            "skm_size": self.skm.size(),
            "total_memories": self.spm.size() + self.tem.size() + self.skm.size(),
        }
