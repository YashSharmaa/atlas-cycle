"""Embedding generation for text similarity."""

import hashlib
import os
from typing import Dict, List, Optional

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential


class EmbeddingGenerator:
    """Generate embeddings for text using OpenAI's embedding models."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "text-embedding-3-small",
        cache_embeddings: bool = True,
    ) -> None:
        """
        Initialize embedding generator.

        Args:
            api_key: OpenAI API key
            model: Embedding model name
            cache_embeddings: Whether to cache embeddings
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")

        self.model = model
        self.client = OpenAI(api_key=self.api_key)
        self.cache_embeddings = cache_embeddings
        self._cache: Dict[str, List[float]] = {}

    def _text_hash(self, text: str) -> str:
        """Generate hash for text caching."""
        return hashlib.md5(text.encode()).hexdigest()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def embed(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Input text

        Returns:
            Embedding vector
        """
        # Check cache
        if self.cache_embeddings:
            text_hash = self._text_hash(text)
            if text_hash in self._cache:
                return self._cache[text_hash]

        # Generate embedding
        response = self.client.embeddings.create(input=[text], model=self.model)
        embedding = response.data[0].embedding

        # Cache result
        if self.cache_embeddings:
            self._cache[text_hash] = embedding

        return embedding

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def embed_batch(
        self, texts: List[str], batch_size: int = 32
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.

        Args:
            texts: List of input texts
            batch_size: Batch size for API calls

        Returns:
            List of embedding vectors
        """
        embeddings: List[List[float]] = []

        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]

            # Check cache for each text
            batch_embeddings: List[Optional[List[float]]] = [None] * len(batch)
            texts_to_embed = []
            indices_to_embed = []

            for j, text in enumerate(batch):
                if self.cache_embeddings:
                    text_hash = self._text_hash(text)
                    if text_hash in self._cache:
                        batch_embeddings[j] = self._cache[text_hash]
                        continue

                texts_to_embed.append(text)
                indices_to_embed.append(j)

            # Generate embeddings for uncached texts
            if texts_to_embed:
                response = self.client.embeddings.create(
                    input=texts_to_embed, model=self.model
                )

                for k, (text, embedding_obj) in enumerate(
                    zip(texts_to_embed, response.data)
                ):
                    embedding = embedding_obj.embedding
                    idx = indices_to_embed[k]
                    batch_embeddings[idx] = embedding

                    # Cache result
                    if self.cache_embeddings:
                        text_hash = self._text_hash(text)
                        self._cache[text_hash] = embedding

            embeddings.extend([emb for emb in batch_embeddings if emb is not None])

        return embeddings

    def clear_cache(self) -> None:
        """Clear the embedding cache."""
        self._cache.clear()

    def cache_size(self) -> int:
        """Get number of cached embeddings."""
        return len(self._cache)
