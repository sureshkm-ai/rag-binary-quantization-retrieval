"""Binary quantized Qdrant vector store implementation."""

from typing import List
from tqdm import tqdm

from qdrant_client import QdrantClient, models

from rag_bq.vector_stores.base import BaseVectorStore
from rag_bq.config import VectorStoreSettings, get_settings
from rag_bq.utils import get_logger, batch_iterate, calculate_num_batches

logger = get_logger(__name__)


class QdrantBinaryQuantizedVectorStore(BaseVectorStore):
    """Qdrant vector store with binary quantization enabled."""

    def __init__(
        self,
        collection_name: str | None = None,
        vector_dim: int | None = None,
        batch_size: int | None = None,
        settings: VectorStoreSettings | None = None
    ) -> None:
        """Initialize Qdrant binary quantized vector store.

        Args:
            collection_name: Name of the collection. If None, uses settings.
            vector_dim: Dimension of vectors. If None, uses settings.
            batch_size: Batch size for ingestion. If None, uses settings.
            settings: Optional vector store settings. If None, uses global settings.
        """
        if settings is None:
            settings = get_settings().vector_store

        self._collection_name = collection_name or settings.bq_collection_name
        self._vector_dim = vector_dim or settings.vector_dim
        self._batch_size = batch_size or settings.ingest_batch_size
        self._settings = settings

        logger.info(
            f"Initializing binary quantized Qdrant vector store: {self._collection_name}"
        )
        self._client = self._create_client()

    def _create_client(self) -> QdrantClient:
        """Create Qdrant client.

        Returns:
            QdrantClient: Qdrant client instance

        Raises:
            RuntimeError: If client creation fails
        """
        try:
            client = QdrantClient(
                url=self._settings.qdrant_url,
                prefer_grpc=self._settings.use_grpc
            )
            logger.info(f"Connected to Qdrant at {self._settings.qdrant_url}")
            return client
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise RuntimeError(f"Failed to connect to Qdrant: {e}") from e

    def create_collection(self) -> None:
        """Create the vector collection with binary quantization.

        Raises:
            RuntimeError: If collection creation fails
        """
        try:
            if self.collection_exists():
                logger.info(f"Collection '{self._collection_name}' already exists")
                return

            logger.info(
                f"Creating binary quantized collection '{self._collection_name}'"
            )

            # Convert string distance to enum
            distance_map = {
                "DOT": models.Distance.DOT,
                "COSINE": models.Distance.COSINE,
                "EUCLID": models.Distance.EUCLID,
            }
            distance = distance_map.get(
                self._settings.distance_metric,
                models.Distance.DOT
            )

            self._client.create_collection(
                collection_name=self._collection_name,
                vectors_config=models.VectorParams(
                    size=self._vector_dim,
                    distance=distance,
                    on_disk=self._settings.on_disk
                ),
                optimizers_config=models.OptimizersConfigDiff(
                    default_segment_number=self._settings.default_segment_number,
                    indexing_threshold=0
                ),
                # Enable binary quantization
                quantization_config=models.BinaryQuantization(
                    binary=models.BinaryQuantizationConfig(
                        always_ram=True
                    )
                )
            )

            logger.info(
                f"Binary quantized collection '{self._collection_name}' created successfully"
            )

        except Exception as e:
            logger.error(f"Failed to create collection: {e}")
            raise RuntimeError(f"Failed to create collection: {e}") from e

    def collection_exists(self) -> bool:
        """Check if the collection exists.

        Returns:
            bool: True if collection exists, False otherwise
        """
        try:
            return self._client.collection_exists(collection_name=self._collection_name)
        except Exception as e:
            logger.error(f"Failed to check collection existence: {e}")
            return False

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
        if len(contexts) != len(embeddings):
            raise ValueError(
                f"Contexts and embeddings must have same length. "
                f"Got {len(contexts)} contexts and {len(embeddings)} embeddings"
            )

        if not contexts:
            logger.warning("No data to ingest")
            return

        logger.info(
            f"Ingesting {len(contexts)} documents into '{self._collection_name}' "
            f"with batch size {self._batch_size}"
        )

        try:
            num_batches = calculate_num_batches(len(contexts), self._batch_size)

            for batch_contexts, batch_embeddings in tqdm(
                zip(
                    batch_iterate(contexts, self._batch_size),
                    batch_iterate(embeddings, self._batch_size)
                ),
                total=num_batches,
                desc="Ingesting in batches"
            ):
                self._client.upload_collection(
                    collection_name=self._collection_name,
                    vectors=batch_embeddings,
                    payload=[{"context": context} for context in batch_contexts]
                )

            # Update indexing threshold after ingestion
            self._client.update_collection(
                collection_name=self._collection_name,
                optimizer_config=models.OptimizersConfigDiff(
                    indexing_threshold=self._settings.indexing_threshold
                )
            )

            logger.info(f"Successfully ingested {len(contexts)} documents")

        except Exception as e:
            logger.error(f"Failed to ingest data: {e}")
            raise RuntimeError(f"Failed to ingest data: {e}") from e

    def delete_collection(self) -> None:
        """Delete the collection.

        Raises:
            RuntimeError: If deletion fails
        """
        try:
            if not self.collection_exists():
                logger.warning(f"Collection '{self._collection_name}' does not exist")
                return

            self._client.delete_collection(collection_name=self._collection_name)
            logger.info(f"Collection '{self._collection_name}' deleted successfully")

        except Exception as e:
            logger.error(f"Failed to delete collection: {e}")
            raise RuntimeError(f"Failed to delete collection: {e}") from e

    @property
    def collection_name(self) -> str:
        """Get the name of the collection.

        Returns:
            str: Collection name
        """
        return self._collection_name

    @property
    def client(self) -> QdrantClient:
        """Get the underlying Qdrant client.

        Returns:
            QdrantClient: Qdrant client instance
        """
        return self._client
