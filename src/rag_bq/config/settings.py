"""Configuration management using Pydantic Settings."""

from typing import Literal
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class EmbeddingSettings(BaseSettings):
    """Embedding model configuration."""

    model_name: str = Field(
        default="nomic-ai/nomic-embed-text-v1.5",
        description="HuggingFace embedding model name"
    )
    batch_size: int = Field(
        default=32,
        description="Batch size for embedding generation",
        gt=0
    )
    cache_dir: Path = Field(
        default=Path("./hf_cache"),
        description="Cache directory for HuggingFace models"
    )
    trust_remote_code: bool = Field(
        default=True,
        description="Trust remote code for model loading"
    )

    model_config = SettingsConfigDict(
        env_prefix="EMBEDDING_",
        case_sensitive=False
    )


class VectorStoreSettings(BaseSettings):
    """Vector store (Qdrant) configuration."""

    qdrant_url: str = Field(
        default="http://localhost:6333",
        description="Qdrant server URL"
    )
    use_grpc: bool = Field(
        default=True,
        description="Use gRPC for Qdrant connection"
    )
    vector_dim: int = Field(
        default=768,
        description="Vector dimension",
        gt=0
    )
    distance_metric: Literal["DOT", "COSINE", "EUCLID"] = Field(
        default="DOT",
        description="Distance metric for similarity"
    )
    on_disk: bool = Field(
        default=True,
        description="Store vectors on disk"
    )
    default_segment_number: int = Field(
        default=5,
        description="Number of segments for optimization"
    )
    indexing_threshold: int = Field(
        default=20000,
        description="Indexing threshold for optimization"
    )
    ingest_batch_size: int = Field(
        default=512,
        description="Batch size for vector ingestion",
        gt=0
    )

    # Collection names
    standard_collection_name: str = Field(
        default="squad_collection",
        description="Collection name for standard retriever"
    )
    bq_collection_name: str = Field(
        default="squad_collection_bq",
        description="Collection name for binary quantized retriever"
    )

    model_config = SettingsConfigDict(
        env_prefix="",
        case_sensitive=False
    )


class RetrieverSettings(BaseSettings):
    """Retriever configuration."""

    top_k: int = Field(
        default=5,
        description="Number of results to retrieve",
        gt=0
    )
    search_timeout: int = Field(
        default=1000,
        description="Search timeout in milliseconds",
        gt=0
    )
    quantization_rescore: bool = Field(
        default=True,
        description="Enable rescoring for quantized search"
    )
    quantization_oversampling: float = Field(
        default=2.0,
        description="Oversampling factor for quantization",
        gt=0.0
    )

    model_config = SettingsConfigDict(
        env_prefix="",
        case_sensitive=False
    )


class LLMSettings(BaseSettings):
    """LLM (Ollama) configuration."""

    model_name: str = Field(
        default="llama3.2:1b",
        description="Ollama model name"
    )
    base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama server URL"
    )
    request_timeout: float = Field(
        default=120.0,
        description="Request timeout in seconds",
        gt=0.0
    )

    model_config = SettingsConfigDict(
        env_prefix="OLLAMA_",
        case_sensitive=False
    )


class DataSettings(BaseSettings):
    """Data loading configuration."""

    dataset_name: str = Field(
        default="squad",
        description="HuggingFace dataset name"
    )
    dataset_split: str = Field(
        default="train",
        description="Dataset split to use"
    )
    cache_dir: Path = Field(
        default=Path("./data"),
        description="Data cache directory"
    )
    embeddings_cache_dir: Path = Field(
        default=Path("./data/embeddings"),
        description="Embeddings cache directory"
    )

    model_config = SettingsConfigDict(
        env_prefix="DATASET_",
        case_sensitive=False
    )


class LoggingSettings(BaseSettings):
    """Logging configuration."""

    level: str = Field(
        default="INFO",
        description="Logging level"
    )
    format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log format string"
    )

    model_config = SettingsConfigDict(
        env_prefix="LOG_",
        case_sensitive=False
    )


class PerformanceSettings(BaseSettings):
    """Performance and metrics configuration."""

    enable_metrics: bool = Field(
        default=True,
        description="Enable performance metrics tracking"
    )

    model_config = SettingsConfigDict(
        env_prefix="",
        case_sensitive=False
    )


class Settings(BaseSettings):
    """Main application settings."""

    embedding: EmbeddingSettings = Field(default_factory=EmbeddingSettings)
    vector_store: VectorStoreSettings = Field(default_factory=VectorStoreSettings)
    retriever: RetrieverSettings = Field(default_factory=RetrieverSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    data: DataSettings = Field(default_factory=DataSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    performance: PerformanceSettings = Field(default_factory=PerformanceSettings)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get or create global settings instance.

    Returns:
        Settings: Global settings instance
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """Reload settings from environment.

    Returns:
        Settings: Newly loaded settings instance
    """
    global _settings
    _settings = Settings()
    return _settings
