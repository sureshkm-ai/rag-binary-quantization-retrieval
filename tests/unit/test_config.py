"""Tests for configuration."""

import pytest
from rag_bq.config import (
    EmbeddingSettings,
    VectorStoreSettings,
    RetrieverSettings,
    LLMSettings,
    Settings,
)


def test_embedding_settings_defaults():
    """Test embedding settings default values."""
    settings = EmbeddingSettings()

    assert settings.model_name == "nomic-ai/nomic-embed-text-v1.5"
    assert settings.batch_size == 32
    assert settings.trust_remote_code is True


def test_vector_store_settings_defaults():
    """Test vector store settings default values."""
    settings = VectorStoreSettings()

    assert settings.qdrant_url == "http://localhost:6333"
    assert settings.use_grpc is True
    assert settings.vector_dim == 768
    assert settings.distance_metric == "DOT"


def test_retriever_settings_defaults():
    """Test retriever settings default values."""
    settings = RetrieverSettings()

    assert settings.top_k == 5
    assert settings.search_timeout == 1000
    assert settings.quantization_rescore is True
    assert settings.quantization_oversampling == 2.0


def test_llm_settings_defaults():
    """Test LLM settings default values."""
    settings = LLMSettings()

    assert settings.model_name == "llama3.2:1b"
    assert settings.base_url == "http://localhost:11434"


def test_settings_nested():
    """Test nested settings structure."""
    settings = Settings()

    assert isinstance(settings.embedding, EmbeddingSettings)
    assert isinstance(settings.vector_store, VectorStoreSettings)
    assert isinstance(settings.retriever, RetrieverSettings)
    assert isinstance(settings.llm, LLMSettings)
