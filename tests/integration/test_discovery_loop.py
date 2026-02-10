"""Integration test for full discovery loop."""

import pytest

from atlas_cycle import DiscoveryEngine
from atlas_cycle.core.config import Config


@pytest.mark.integration
def test_discovery_loop_with_mock(mock_llm, mock_embeddings, test_config) -> None:
    """Test full discovery loop with mocked components."""
    # Create engine with mocked components
    engine = DiscoveryEngine(config=test_config, llm_provider=mock_llm)

    # Override embedding generator
    engine.embedding_generator = mock_embeddings
    engine.generator.embedding_generator = mock_embeddings
    engine.memory.embedding_generator = mock_embeddings

    # Run discovery
    result = engine.discover(
        objective="Test objective",
        domain="test",
        max_iterations=3,
    )

    # Verify results
    assert result.objective == "Test objective"
    assert result.iterations >= 1
    assert result.total_time > 0
    assert result.discovery_report != ""


@pytest.mark.llm
@pytest.mark.slow
def test_discovery_loop_real() -> None:
    """Test full discovery loop with real LLM (requires API key)."""
    config = Config()
    config.search.max_iterations = 3
    config.memory.enabled = False  # Disable for faster test

    try:
        engine = DiscoveryEngine(config=config)

        result = engine.discover(
            objective="Find a simple way to calculate the area of a circle",
            domain="mathematics",
            max_iterations=3,
        )

        assert result.objective != ""
        assert result.iterations >= 1
        assert result.best_solution is not None

    except ValueError as e:
        if "API key" in str(e):
            pytest.skip("OpenAI API key not available")
        raise
