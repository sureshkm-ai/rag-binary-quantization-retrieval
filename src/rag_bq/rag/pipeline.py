"""RAG pipeline implementation."""

from typing import List
from dataclasses import dataclass

from rag_bq.retrievers.base import BaseRetriever, RetrievalResult
from rag_bq.llm.ollama import OllamaLLM
from rag_bq.rag.prompts import format_qa_prompt
from rag_bq.utils import get_logger

logger = get_logger(__name__)


@dataclass
class RAGResponse:
    """Container for RAG pipeline response."""

    query: str
    answer: str
    retrieved_contexts: List[RetrievalResult]
    retriever_type: str

    def __str__(self) -> str:
        """String representation."""
        return (
            f"RAGResponse(\n"
            f"  query={self.query[:100]}...\n"
            f"  answer={self.answer[:100]}...\n"
            f"  num_contexts={len(self.retrieved_contexts)}\n"
            f"  retriever={self.retriever_type}\n"
            f")"
        )


class RAGPipeline:
    """RAG pipeline combining retrieval and generation."""

    def __init__(
        self,
        retriever: BaseRetriever,
        llm: OllamaLLM | None = None
    ) -> None:
        """Initialize RAG pipeline.

        Args:
            retriever: Retriever instance
            llm: LLM instance. If None, creates default OllamaLLM.
        """
        self._retriever = retriever
        self._llm = llm or OllamaLLM()

        logger.info(
            f"Initialized RAG pipeline with {retriever.retriever_type} retriever "
            f"and {self._llm.model_name} LLM"
        )

    def generate_context(self, query: str, top_k: int = 5) -> str:
        """Generate context string from retrieved results.

        Args:
            query: Query string
            top_k: Number of results to retrieve

        Returns:
            str: Concatenated context string

        Raises:
            ValueError: If query is empty
        """
        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        # Retrieve relevant contexts
        results = self._retriever.search(query, limit=top_k)

        if not results:
            logger.warning("No contexts retrieved")
            return ""

        # Concatenate contexts with separators
        contexts = [result.context for result in results]
        combined_context = "\n\n---\n\n".join(contexts)

        logger.debug(f"Generated context from {len(contexts)} retrieved results")
        return combined_context

    def query(self, query: str, top_k: int = 5) -> RAGResponse:
        """Execute RAG pipeline: retrieve + generate.

        Args:
            query: User query
            top_k: Number of contexts to retrieve

        Returns:
            RAGResponse: Pipeline response with answer and contexts

        Raises:
            ValueError: If query is empty
            RuntimeError: If pipeline execution fails
        """
        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        logger.info(f"Processing RAG query: {query[:100]}...")

        try:
            # Retrieve contexts
            retrieved_results = self._retriever.search(query, limit=top_k)

            if not retrieved_results:
                logger.warning("No contexts retrieved, generating answer without context")
                context_str = ""
            else:
                contexts = [result.context for result in retrieved_results]
                context_str = "\n\n---\n\n".join(contexts)

            # Format prompt
            prompt = format_qa_prompt(query=query, context=context_str)

            # Generate answer
            answer = self._llm.complete(prompt)

            # Create response
            response = RAGResponse(
                query=query,
                answer=answer,
                retrieved_contexts=retrieved_results,
                retriever_type=self._retriever.retriever_type
            )

            logger.info(f"RAG query completed successfully")
            return response

        except Exception as e:
            logger.error(f"RAG pipeline failed: {e}")
            raise RuntimeError(f"RAG pipeline failed: {e}") from e

    @property
    def retriever(self) -> BaseRetriever:
        """Get the retriever instance.

        Returns:
            BaseRetriever: Retriever instance
        """
        return self._retriever

    @property
    def llm(self) -> OllamaLLM:
        """Get the LLM instance.

        Returns:
            OllamaLLM: LLM instance
        """
        return self._llm
