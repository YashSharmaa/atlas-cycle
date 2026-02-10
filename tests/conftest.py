"""Pytest configuration and fixtures."""

import pytest

from atlas_cycle.core.config import Config
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.tools.llm import LLMProvider


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing."""

    def __init__(self) -> None:
        self.call_count = 0

    def generate(
        self, prompt: str, system: str | None = None, temperature: float = 0.7, max_tokens: int = 2000
    ) -> str:
        self.call_count += 1
        return """PROPOSAL 1:
APPROACH: Test approach
CODE: def test(): return 42
PROTOCOL: N/A
PARAMETERS: {}
RATIONALE: Test rationale"""

    def generate_batch(
        self, prompts: list[str], system: str | None = None, temperature: float = 0.7, max_tokens: int = 2000
    ) -> list[str]:
        return [self.generate(p, system, temperature, max_tokens) for p in prompts]


class MockEmbeddingGenerator:
    """Mock embedding generator for testing."""

    def embed(self, text: str) -> list[float]:
        # Simple mock embedding
        return [0.1] * 1536

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]


@pytest.fixture
def mock_llm() -> MockLLMProvider:
    """Provide mock LLM for testing."""
    return MockLLMProvider()


@pytest.fixture
def mock_embeddings() -> MockEmbeddingGenerator:
    """Provide mock embeddings for testing."""
    return MockEmbeddingGenerator()


@pytest.fixture
def test_config() -> Config:
    """Provide test configuration."""
    config = Config()
    config.memory.enabled = False  # Disable for unit tests
    config.search.max_iterations = 5
    return config
