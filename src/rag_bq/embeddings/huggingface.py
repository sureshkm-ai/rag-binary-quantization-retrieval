"""HuggingFace embedding implementation."""

from typing import List
from pathlib import Path
from tqdm import tqdm

from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from rag_bq.embeddings.base import BaseEmbedder
from rag_bq.config import EmbeddingSettings, get_settings
from rag_bq.utils import get_logger, batch_iterate, calculate_num_batches

logger = get_logger(__name__)


class HuggingFaceEmbedder(BaseEmbedder):
    """HuggingFace-based embedding model implementation."""

    def __init__(
        self,
        model_name: str | None = None,
        batch_size: int | None = None,
        cache_dir: Path | None = None,
        trust_remote_code: bool | None = None,
        settings: EmbeddingSettings | None = None
    ) -> None:
        """Initialize HuggingFace embedder.

        Args:
            model_name: HuggingFace model name. If None, uses settings.
            batch_size: Batch size for embedding generation. If None, uses settings.
            cache_dir: Cache directory for models. If None, uses settings.
            trust_remote_code: Whether to trust remote code. If None, uses settings.
            settings: Optional embedding settings. If None, uses global settings.
        """
        if settings is None:
            settings = get_settings().embedding

        self._model_name = model_name or settings.model_name
        self._batch_size = batch_size or settings.batch_size
        self._cache_dir = cache_dir or settings.cache_dir
        self._trust_remote_code = (
            trust_remote_code if trust_remote_code is not None
            else settings.trust_remote_code
        )

        logger.info(f"Initializing HuggingFace embedder: {self._model_name}")
        self._embed_model = self._load_embed_model()
        self._embedding_dim = self._detect_embedding_dim()
        logger.info(f"Embedder initialized with dimension: {self._embedding_dim}")

    def _load_embed_model(self) -> HuggingFaceEmbedding:
        """Load the HuggingFace embedding model.

        Returns:
            HuggingFaceEmbedding: Loaded embedding model

        Raises:
            RuntimeError: If model loading fails
        """
        try:
            self._cache_dir.mkdir(parents=True, exist_ok=True)

            embed_model = HuggingFaceEmbedding(
                model_name=self._model_name,
                trust_remote_code=self._trust_remote_code,
                cache_folder=str(self._cache_dir)
            )
            return embed_model
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise RuntimeError(f"Failed to load embedding model: {e}") from e

    def _detect_embedding_dim(self) -> int:
        """Detect the embedding dimension by generating a test embedding.

        Returns:
            int: Embedding dimension
        """
        test_embedding = self._embed_model.get_text_embedding("test")
        return len(test_embedding)

    def get_text_embedding_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts.

        Args:
            texts: List of text strings to embed

        Returns:
            List[List[float]]: List of embedding vectors

        Raises:
            ValueError: If texts list is empty
            RuntimeError: If embedding generation fails
        """
        if not texts:
            raise ValueError("texts list cannot be empty")

        try:
            embeddings = self._embed_model.get_text_embedding_batch(texts)
            return embeddings
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            raise RuntimeError(f"Failed to generate embeddings: {e}") from e

    def get_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for a single query.

        Args:
            query: Query string to embed

        Returns:
            List[float]: Embedding vector

        Raises:
            ValueError: If query is empty
            RuntimeError: If embedding generation fails
        """
        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        try:
            embedding = self._embed_model.get_query_embedding(query)
            return embedding
        except Exception as e:
            logger.error(f"Failed to generate query embedding: {e}")
            raise RuntimeError(f"Failed to generate query embedding: {e}") from e

    def embed_corpus(
        self,
        contexts: List[str],
        show_progress: bool = True
    ) -> List[List[float]]:
        """Embed a corpus of texts with batching and progress tracking.

        Args:
            contexts: List of text contexts to embed
            show_progress: Whether to show progress bar

        Returns:
            List[List[float]]: List of embedding vectors

        Raises:
            ValueError: If contexts list is empty
        """
        if not contexts:
            raise ValueError("contexts list cannot be empty")

        logger.info(f"Embedding {len(contexts)} contexts with batch size {self._batch_size}")

        embeddings: List[List[float]] = []
        num_batches = calculate_num_batches(len(contexts), self._batch_size)

        iterator = batch_iterate(contexts, self._batch_size)
        if show_progress:
            iterator = tqdm(
                iterator,
                total=num_batches,
                desc="Embedding data in batches"
            )

        for batch_context in iterator:
            batch_embeddings = self.get_text_embedding_batch(batch_context)
            embeddings.extend(batch_embeddings)

        logger.info(f"Successfully embedded {len(embeddings)} contexts")
        return embeddings

    @property
    def embedding_dim(self) -> int:
        """Get the dimension of embeddings produced by this model.

        Returns:
            int: Embedding dimension
        """
        return self._embedding_dim

    @property
    def model_name(self) -> str:
        """Get the name of the embedding model.

        Returns:
            str: Model name
        """
        return self._model_name

    @property
    def batch_size(self) -> int:
        """Get the batch size used for embedding generation.

        Returns:
            int: Batch size
        """
        return self._batch_size
