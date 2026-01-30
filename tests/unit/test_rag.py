"""Tests for RAG pipeline."""

import pytest
from unittest.mock import Mock
from rag_bq.rag import RAGPipeline, RAGResponse
from rag_bq.retrievers.base import RetrievalResult


def test_rag_pipeline_initialization(mock_llm):
    """Test RAG pipeline initialization."""
    retriever = Mock()
    retriever.retriever_type = "test"

    pipeline = RAGPipeline(retriever, mock_llm)

    assert pipeline.retriever == retriever
    assert pipeline.llm == mock_llm


def test_rag_pipeline_query(mock_llm):
    """Test RAG pipeline query."""
    # Setup mock retriever
    retriever = Mock()
    retriever.retriever_type = "test"
    retriever.search.return_value = [
        RetrievalResult(context="Test context 1", score=0.9),
        RetrievalResult(context="Test context 2", score=0.8),
    ]

    # Setup pipeline
    pipeline = RAGPipeline(retriever, mock_llm)

    # Execute query
    response = pipeline.query("test query", top_k=2)

    # Verify
    assert isinstance(response, RAGResponse)
    assert response.query == "test query"
    assert response.answer == "This is a test answer."
    assert len(response.retrieved_contexts) == 2
    assert response.retriever_type == "test"

    # Verify retriever was called
    retriever.search.assert_called_once_with("test query", limit=2)

    # Verify LLM was called
    mock_llm.complete.assert_called_once()


def test_rag_pipeline_empty_query(mock_llm):
    """Test RAG pipeline with empty query."""
    retriever = Mock()
    retriever.retriever_type = "test"

    pipeline = RAGPipeline(retriever, mock_llm)

    with pytest.raises(ValueError, match="query cannot be empty"):
        pipeline.query("")


def test_rag_pipeline_no_results(mock_llm):
    """Test RAG pipeline with no retrieval results."""
    retriever = Mock()
    retriever.retriever_type = "test"
    retriever.search.return_value = []

    pipeline = RAGPipeline(retriever, mock_llm)

    response = pipeline.query("test query")

    assert response.answer == "This is a test answer."
    assert len(response.retrieved_contexts) == 0


def test_generate_context():
    """Test context generation."""
    retriever = Mock()
    retriever.retriever_type = "test"
    retriever.search.return_value = [
        RetrievalResult(context="Context 1", score=0.9),
        RetrievalResult(context="Context 2", score=0.8),
    ]

    llm = Mock()
    pipeline = RAGPipeline(retriever, llm)

    context = pipeline.generate_context("test query", top_k=2)

    assert "Context 1" in context
    assert "Context 2" in context
    assert "---" in context  # Separator
