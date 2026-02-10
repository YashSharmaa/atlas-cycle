"""Base classes for memory systems."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple


class MemoryBackend(ABC):
    """Abstract base class for memory storage backends."""

    @abstractmethod
    def store(
        self,
        key: str,
        value: Any,
        embedding: Optional[List[float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Store a memory."""
        pass

    @abstractmethod
    def retrieve(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[str, Any, float]]:
        """
        Retrieve memories by similarity.

        Returns:
            List of (key, value, similarity_score) tuples
        """
        pass

    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """Get a specific memory by key."""
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        """Delete a memory."""
        pass

    @abstractmethod
    def size(self) -> int:
        """Get number of stored memories."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all memories."""
        pass
