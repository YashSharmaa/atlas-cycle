"""Configuration management for Atlas Cycle."""

from pathlib import Path
from typing import Dict, List, Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMConfig(BaseSettings):
    """LLM provider configuration."""

    provider: Literal["openai", "azure", "openrouter"] = "openai"
    model: str = "gpt-4"
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2000, gt=0)
    timeout: int = Field(default=60, gt=0)
    api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")


class EmbeddingsConfig(BaseSettings):
    """Embedding model configuration."""

    model: str = "text-embedding-3-small"
    dimension: int = 1536
    batch_size: int = 32


class MemoryConfig(BaseSettings):
    """Memory system configuration."""

    enabled: bool = True
    backend: Literal["chromadb", "faiss", "memory"] = "chromadb"
    persistence_path: Path = Field(default=Path("./chroma_db"))
    tem_capacity: int = 100
    spm_capacity: int = 50
    skm_novelty_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class SearchConfig(BaseSettings):
    """Solution search configuration."""

    algorithm: Literal["graph_augmented_mcts", "mcts", "random"] = "graph_augmented_mcts"
    max_iterations: int = 50
    parallel_experiments: int = 4
    ucb_constant: float = Field(default=1.414, gt=0.0)  # sqrt(2)
    operator_weights: Dict[str, float] = Field(
        default_factory=lambda: {
            "primary": 0.4,
            "intra_branch": 0.3,
            "cross_branch": 0.2,
            "multi_branch": 0.1,
        }
    )


class GenerationConfig(BaseSettings):
    """Generation subsystem configuration."""

    max_flow_depth: int = 5
    reasoning_paths: List[str] = Field(
        default_factory=lambda: ["direct", "search_augmented", "self_driven"]
    )
    knowledge_graph_size_limit: int = 100000


class LoggingConfig(BaseSettings):
    """Logging configuration."""

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    file: Optional[Path] = Field(default=Path("./logs/atlas_cycle.log"))
    structured: bool = True


class ExecutionConfig(BaseSettings):
    """Execution environment configuration."""

    timeout_seconds: int = 300
    retry_attempts: int = 3
    isolation: Literal["process", "docker", "none"] = "process"


class Config(BaseSettings):
    """Main configuration for Atlas Cycle."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    llm: LLMConfig = Field(default_factory=LLMConfig)
    embeddings: EmbeddingsConfig = Field(default_factory=EmbeddingsConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    search: SearchConfig = Field(default_factory=SearchConfig)
    generation: GenerationConfig = Field(default_factory=GenerationConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    execution: ExecutionConfig = Field(default_factory=ExecutionConfig)

    @classmethod
    def from_yaml(cls, path: Path) -> "Config":
        """Load configuration from YAML file."""
        import yaml

        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)

    def to_dict(self) -> Dict:
        """Convert config to dictionary."""
        return self.model_dump()
