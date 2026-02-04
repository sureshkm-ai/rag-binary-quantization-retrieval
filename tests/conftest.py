"""Pytest fixtures and configuration."""

import pytest
from typing import List
from unittest.mock import Mock, MagicMock


@pytest.fixture
def sample_contexts() -> List[str]:
    """Sample contexts for testing."""
    return [
        "Python is a high-level programming language.",
        "Machine learning is a subset of artificial intelligence.",
        "The Eiffel Tower is located in Paris, France.",
    ]


@pytest.fixture
def sample_embeddings() -> List[List[float]]:
    """Sample embeddings for testing."""
    return [
        [0.1] * 768,
        [0.2] * 768,
        [0.3] * 768,
    ]


@pytest.fixture
def sample_query() -> str:
    """Sample query for testing."""
    return "What is Python?"


@pytest.fixture
def sample_query_embedding() -> List[float]:
    """Sample query embedding for testing."""
    return [0.15] * 768


@pytest.fixture
def mock_embedder():
    """Mock embedder for testing."""
    embedder = Mock()
    embedder.get_text_embedding_batch.return_value = [[0.1] * 768, [0.2] * 768]
    embedder.get_query_embedding.return_value = [0.15] * 768
    embedder.embedding_dim = 768
    embedder.model_name = "test-model"
    return embedder


@pytest.fixture
def mock_vector_store():
    """Mock vector store for testing."""
    store = Mock()
    store.collection_name = "test_collection"
    store.collection_exists.return_value = False
    store.client = Mock()
    return store


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    llm = Mock()
    llm.complete.return_value = "This is a test answer."
    llm.model_name = "test-llm"
    return llm
