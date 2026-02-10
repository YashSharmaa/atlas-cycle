"""Strategy-Procedural Memory (SPM) for reusable reasoning patterns."""

from typing import Dict, List, Optional

from atlas_cycle.core.types import SPMPattern
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.tools.vector_db import VectorDB
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class StrategyProceduralMemory:
    """
    Strategy-Procedural Memory stores reusable reasoning and procedural patterns.

    Supports the deep research capability by providing proven strategies and
    failure modes to avoid.
    """

    def __init__(
        self,
        vector_db: VectorDB,
        embedding_generator: EmbeddingGenerator,
        capacity: int = 50,
    ) -> None:
        """
        Initialize SPM.

        Args:
            vector_db: Vector database for storage
            embedding_generator: Embedding generator
            capacity: Maximum number of patterns to store
        """
        self.vector_db = vector_db
        self.embedding_generator = embedding_generator
        self.capacity = capacity
        self.patterns: Dict[str, SPMPattern] = {}
        logger.info("StrategyProceduralMemory initialized", capacity=capacity)

    def store(self, pattern: SPMPattern) -> None:
        """Store a procedural pattern."""
        # Generate embedding from pattern description
        pattern_text = (
            f"Domain: {pattern.domain}. "
            f"Success rate: {pattern.success_rate}. "
            f"Actions: {pattern.effective_actions}"
        )

        if pattern.embedding is None:
            pattern.embedding = self.embedding_generator.embed(pattern_text)

        # Store in vector DB
        self.vector_db.add(
            ids=[pattern.trajectory_id],
            embeddings=[pattern.embedding],
            documents=[pattern_text],
            metadatas=[
                {
                    "domain": pattern.domain,
                    "success_rate": pattern.success_rate,
                    "type": "spm_pattern",
                }
            ],
        )

        # Store in local dict
        self.patterns[pattern.trajectory_id] = pattern

        # Enforce capacity by removing lowest success rate patterns
        if len(self.patterns) > self.capacity:
            self._evict_lowest_quality()

        logger.debug(
            "Pattern stored",
            trajectory_id=pattern.trajectory_id,
            success_rate=pattern.success_rate,
        )

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        domain: Optional[str] = None,
    ) -> List[SPMPattern]:
        """
        Retrieve relevant patterns.

        Args:
            query: Query describing the task or context
            top_k: Number of patterns to retrieve
            domain: Optional domain filter

        Returns:
            List of relevant patterns
        """
        query_embedding = self.embedding_generator.embed(query)

        # Build filter (ChromaDB format)
        filters = [{"type": {"$eq": "spm_pattern"}}]
        if domain:
            filters.append({"domain": {"$eq": domain}})

        filter_dict = {"$and": filters} if len(filters) > 1 else filters[0] if filters else None

        # Query vector DB
        results = self.vector_db.query(
            query_embedding=query_embedding,
            top_k=top_k,
            filter=filter_dict,
        )

        # Retrieve full patterns
        patterns = []
        for doc_id, distance, _, _ in results:
            if doc_id in self.patterns:
                patterns.append(self.patterns[doc_id])

        logger.debug(
            "Patterns retrieved",
            query_length=len(query),
            num_retrieved=len(patterns),
        )

        return patterns

    def _evict_lowest_quality(self) -> None:
        """Remove pattern with lowest success rate."""
        if not self.patterns:
            return

        # Find pattern with lowest success rate
        worst_id = min(self.patterns.keys(), key=lambda k: self.patterns[k].success_rate)

        # Remove from both stores
        self.vector_db.delete([worst_id])
        del self.patterns[worst_id]

        logger.debug("Pattern evicted", trajectory_id=worst_id)

    def size(self) -> int:
        """Get number of stored patterns."""
        return len(self.patterns)

    def clear(self) -> None:
        """Clear all patterns."""
        self.vector_db.clear()
        self.patterns.clear()
        logger.info("SPM cleared")
