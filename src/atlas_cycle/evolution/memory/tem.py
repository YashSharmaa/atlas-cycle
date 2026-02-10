"""Task-Episodic Memory (TEM) for within-trajectory learning."""

from collections import deque
from typing import Dict, List, Optional

from atlas_cycle.core.types import Proposal, TEMEpisode
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class TaskEpisodicMemory:
    """
    Task-Episodic Memory stores fine-grained, within-trajectory experiences.

    Provides short-term memory for rapid adaptation during iterative experimentation.
    """

    def __init__(
        self,
        embedding_generator: EmbeddingGenerator,
        capacity: int = 100,
    ) -> None:
        """
        Initialize TEM.

        Args:
            embedding_generator: Embedding generator for similarity search
            capacity: Maximum number of episodes to store
        """
        self.embedding_generator = embedding_generator
        self.capacity = capacity
        self.episodes: deque[TEMEpisode] = deque(maxlen=capacity)
        logger.info("TaskEpisodicMemory initialized", capacity=capacity)

    def store(self, episode: TEMEpisode) -> None:
        """Store an episode."""
        self.episodes.append(episode)
        logger.debug(
            "Episode stored",
            episode_id=episode.episode_id,
            improvement=episode.improvement,
        )

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filter_improvement: Optional[bool] = None,
    ) -> List[TEMEpisode]:
        """
        Retrieve relevant episodes.

        Args:
            query: Query text (typically current hypothesis or method description)
            top_k: Number of episodes to retrieve
            filter_improvement: If True, only return episodes with improvement

        Returns:
            List of relevant episodes
        """
        if not self.episodes:
            return []

        # Generate query embedding
        query_embedding = self.embedding_generator.embed(query)

        # Filter by improvement if requested
        candidates = [
            ep
            for ep in self.episodes
            if filter_improvement is None or ep.improvement == filter_improvement
        ]

        if not candidates:
            return []

        # Compute similarities
        similarities: List[tuple[TEMEpisode, float]] = []
        for episode in candidates:
            # Generate embedding from method description
            method_text = f"{episode.method.code or ''} {episode.method.protocol or ''}"
            if not method_text.strip():
                continue

            method_embedding = self.embedding_generator.embed(method_text)

            # Cosine similarity
            import numpy as np

            query_norm = np.linalg.norm(query_embedding)
            method_norm = np.linalg.norm(method_embedding)

            if query_norm > 0 and method_norm > 0:
                similarity = float(
                    np.dot(query_embedding, method_embedding) / (query_norm * method_norm)
                )
                similarities.append((episode, similarity))

        # Sort by similarity and return top_k
        similarities.sort(key=lambda x: x[1], reverse=True)
        retrieved = [ep for ep, _ in similarities[:top_k]]

        logger.debug(
            "Episodes retrieved",
            query_length=len(query),
            num_retrieved=len(retrieved),
        )

        return retrieved

    def get_recent(self, n: int = 10) -> List[TEMEpisode]:
        """Get the N most recent episodes."""
        return list(self.episodes)[-n:]

    def get_successful(self) -> List[TEMEpisode]:
        """Get all episodes with improvement."""
        return [ep for ep in self.episodes if ep.improvement]

    def size(self) -> int:
        """Get number of stored episodes."""
        return len(self.episodes)

    def clear(self) -> None:
        """Clear all episodes."""
        self.episodes.clear()
        logger.info("TEM cleared")
