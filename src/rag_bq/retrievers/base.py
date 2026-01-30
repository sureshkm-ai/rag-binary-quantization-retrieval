"""Base interface for retrievers."""

from abc import ABC, abstractmethod
from typing import List, Any
from dataclasses import dataclass


@dataclass
class RetrievalResult:
    """Container for a single retrieval result."""

    context: str
    score: float
    metadata: dict[str, Any] | None = None

    def __str__(self) -> str:
        """String representation."""
        return f"RetrievalResult(score={self.score:.4f}, context={self.context[:100]}...)"


class BaseRetriever(ABC):
    """Abstract base class for retrievers."""

    @abstractmethod
    def search(self, query: str, limit: int = 5) -> List[RetrievalResult]:
        """Search for relevant contexts given a query.

        Args:
            query: Query string
            limit: Maximum number of results to return

        Returns:
            List[RetrievalResult]: List of retrieval results sorted by relevance

        Raises:
            ValueError: If query is empty or limit is invalid
            RuntimeError: If search fails
        """
        pass

    @property
    @abstractmethod
    def retriever_type(self) -> str:
        """Get the type/name of this retriever.

        Returns:
            str: Retriever type (e.g., 'standard', 'binary_quantized')
        """
        pass
