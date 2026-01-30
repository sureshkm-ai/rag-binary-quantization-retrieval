"""Base interface for vector stores."""

from abc import ABC, abstractmethod
from typing import List, Any


class BaseVectorStore(ABC):
    """Abstract base class for vector stores."""

    @abstractmethod
    def create_collection(self) -> None:
        """Create the vector collection/index.

        Raises:
            RuntimeError: If collection creation fails
        """
        pass

    @abstractmethod
    def collection_exists(self) -> bool:
        """Check if the collection exists.

        Returns:
            bool: True if collection exists, False otherwise
        """
        pass

    @abstractmethod
    def ingest_data(
        self,
        contexts: List[str],
        embeddings: List[List[float]]
    ) -> None:
        """Ingest data into the vector store.

        Args:
            contexts: List of text contexts
            embeddings: List of embedding vectors

        Raises:
            ValueError: If contexts and embeddings have different lengths
            RuntimeError: If ingestion fails
        """
        pass

    @abstractmethod
    def delete_collection(self) -> None:
        """Delete the collection.

        Raises:
            RuntimeError: If deletion fails
        """
        pass

    @property
    @abstractmethod
    def collection_name(self) -> str:
        """Get the name of the collection.

        Returns:
            str: Collection name
        """
        pass

    @property
    @abstractmethod
    def client(self) -> Any:
        """Get the underlying vector store client.

        Returns:
            Any: Client instance (e.g., QdrantClient)
        """
        pass
