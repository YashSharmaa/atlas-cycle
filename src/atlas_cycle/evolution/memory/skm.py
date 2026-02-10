"""Semantic-Knowledge Memory (SKM) for long-term knowledge accumulation."""

from typing import Dict, List, Optional

from atlas_cycle.core.types import SKMExperience
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.tools.vector_db import VectorDB
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class SemanticKnowledgeMemory:
    """
    Semantic-Knowledge Memory stores long-term cross-session knowledge.

    Accumulates high-level methodological principles and their applicability.
    """

    def __init__(
        self,
        vector_db: VectorDB,
        embedding_generator: EmbeddingGenerator,
        novelty_threshold: float = 0.7,
    ) -> None:
        """
        Initialize SKM.

        Args:
            vector_db: Vector database for storage
            embedding_generator: Embedding generator
            novelty_threshold: Minimum novelty score for storage
        """
        self.vector_db = vector_db
        self.embedding_generator = embedding_generator
        self.novelty_threshold = novelty_threshold
        self.experiences: Dict[str, SKMExperience] = {}
        logger.info(
            "SemanticKnowledgeMemory initialized",
            novelty_threshold=novelty_threshold,
        )

    def store(self, experience: SKMExperience) -> None:
        """Store a knowledge experience."""
        # Generate embedding from experience
        experience_text = (
            f"Methodology: {experience.methodology}. "
            f"Principle: {experience.principle}. "
            f"Applicability: {', '.join(experience.applicability)}"
        )

        if experience.embedding is None:
            experience.embedding = self.embedding_generator.embed(experience_text)

        # Check novelty
        if not self._is_novel(experience.embedding):
            logger.debug(
                "Experience rejected (low novelty)",
                experience_id=experience.experience_id,
            )
            return

        # Store in vector DB
        self.vector_db.add(
            ids=[experience.experience_id],
            embeddings=[experience.embedding],
            documents=[experience_text],
            metadatas=[
                {
                    "methodology": experience.methodology,
                    "novelty_score": experience.novelty_score,
                    "type": "skm_experience",
                }
            ],
        )

        # Store in local dict
        self.experiences[experience.experience_id] = experience

        logger.debug(
            "Experience stored",
            experience_id=experience.experience_id,
            novelty_score=experience.novelty_score,
        )

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> List[SKMExperience]:
        """
        Retrieve relevant experiences.

        Args:
            query: Query describing the task or methodology
            top_k: Number of experiences to retrieve

        Returns:
            List of relevant experiences
        """
        query_embedding = self.embedding_generator.embed(query)

        # Query vector DB (ChromaDB format)
        results = self.vector_db.query(
            query_embedding=query_embedding,
            top_k=top_k,
            filter={"type": {"$eq": "skm_experience"}},
        )

        # Retrieve full experiences
        experiences = []
        for doc_id, distance, _, _ in results:
            if doc_id in self.experiences:
                experiences.append(self.experiences[doc_id])

        logger.debug(
            "Experiences retrieved",
            query_length=len(query),
            num_retrieved=len(experiences),
        )

        return experiences

    def _is_novel(self, embedding: List[float]) -> bool:
        """
        Check if an embedding represents novel knowledge.

        Returns True if the minimum distance to existing embeddings
        is above the novelty threshold.
        """
        if self.vector_db.count() == 0:
            return True

        results = self.vector_db.query(
            query_embedding=embedding,
            top_k=1,
            filter={"type": "skm_experience"},
        )

        if not results:
            return True

        # Distance already represents dissimilarity (1 - cosine similarity)
        _, distance, _, _ = results[0]
        novelty_score = distance

        return novelty_score >= self.novelty_threshold

    def size(self) -> int:
        """Get number of stored experiences."""
        return len(self.experiences)

    def clear(self) -> None:
        """Clear all experiences."""
        self.vector_db.clear()
        self.experiences.clear()
        logger.info("SKM cleared")
