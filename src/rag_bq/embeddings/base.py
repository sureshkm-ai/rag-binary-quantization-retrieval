"""Base interface for embedding models."""

from abc import ABC, abstractmethod
from typing import List


class BaseEmbedder(ABC):
    """Abstract base class for embedding models."""

    @abstractmethod
    def get_text_embedding_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List[List[float]]: List of embedding vectors

        Raises:
            ValueError: If texts list is empty
        """
        pass

    @abstractmethod
    def get_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for a single query.

        Args:
            query: Query string to embed

        Returns:
            List[float]: Embedding vector

        Raises:
            ValueError: If query is empty
        """
        pass

    @property
    @abstractmethod
    def embedding_dim(self) -> int:
        """Get the dimension of embeddings produced by this model.

        Returns:
            int: Embedding dimension
        """
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Get the name of the embedding model.

        Returns:
            str: Model name
        """
        pass
