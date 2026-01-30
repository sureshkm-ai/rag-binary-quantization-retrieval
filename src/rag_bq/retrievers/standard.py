"""Standard retriever implementation."""

from typing import List

from qdrant_client import models

from rag_bq.retrievers.base import BaseRetriever, RetrievalResult
from rag_bq.vector_stores.base import BaseVectorStore
from rag_bq.embeddings.base import BaseEmbedder
from rag_bq.config import RetrieverSettings, get_settings
from rag_bq.utils import get_logger, track_time, get_global_tracker

logger = get_logger(__name__)


class StandardRetriever(BaseRetriever):
    """Standard retriever without binary quantization."""

    def __init__(
        self,
        vector_store: BaseVectorStore,
        embedder: BaseEmbedder,
        settings: RetrieverSettings | None = None
    ) -> None:
        """Initialize standard retriever.

        Args:
            vector_store: Vector store instance
            embedder: Embedder instance
            settings: Optional retriever settings. If None, uses global settings.
        """
        if settings is None:
            settings = get_settings().retriever

        self._vector_store = vector_store
        self._embedder = embedder
        self._settings = settings

        logger.info(
            f"Initialized standard retriever for collection: "
            f"{vector_store.collection_name}"
        )

    def search(self, query: str, limit: int | None = None) -> List[RetrievalResult]:
        """Search for relevant contexts given a query.

        Args:
            query: Query string
            limit: Maximum number of results to return. If None, uses settings.

        Returns:
            List[RetrievalResult]: List of retrieval results sorted by relevance

        Raises:
            ValueError: If query is empty or limit is invalid
            RuntimeError: If search fails
        """
        if not query or not query.strip():
            raise ValueError("query cannot be empty")

        limit = limit or self._settings.top_k

        if limit < 1:
            raise ValueError(f"limit must be >= 1, got {limit}")

        logger.debug(f"Searching for query: {query[:100]}... with limit={limit}")

        try:
            # Generate query embedding
            query_embedding = self._embedder.get_query_embedding(query)

            # Perform search with time tracking
            with track_time(
                "standard_retrieval",
                get_global_tracker(),
                {"query_length": len(query), "limit": limit}
            ):
                client = self._vector_store.client

                # Configure search params with quantization disabled
                search_params = models.SearchParams(
                    quantization=models.QuantizationSearchParams(
                        ignore=True,  # Don't use quantization
                        rescore=self._settings.quantization_rescore,
                        oversampling=self._settings.quantization_oversampling,
                    )
                )

                # Try new API (query_points)
                if hasattr(client, "query_points"):
                    try:
                        resp = client.query_points(
                            collection_name=self._vector_store.collection_name,
                            query=query_embedding,
                            limit=limit,
                            with_payload=True,
                            search_params=search_params,
                            timeout=self._settings.search_timeout,
                        )
                        result = resp.points if hasattr(resp, "points") else resp
                    except TypeError:
                        # Fallback without search_params
                        resp = client.query_points(
                            collection_name=self._vector_store.collection_name,
                            query=query_embedding,
                            limit=limit,
                            with_payload=True,
                            timeout=self._settings.search_timeout,
                        )
                        result = resp.points if hasattr(resp, "points") else resp

                # Try old API (search_points)
                elif hasattr(client, "search_points"):
                    result = client.search_points(
                        collection_name=self._vector_store.collection_name,
                        query_vector=query_embedding,
                        limit=limit,
                        with_payload=True,
                        search_params=search_params,
                        timeout=self._settings.search_timeout,
                    )
                else:
                    raise RuntimeError(
                        "QdrantClient has neither query_points nor search_points. "
                        "Check your qdrant-client installation."
                    )

            # Convert to RetrievalResult
            retrieval_results = []
            for point in result:
                if hasattr(point, "payload") and point.payload and "context" in point.payload:
                    retrieval_results.append(
                        RetrievalResult(
                            context=point.payload["context"],
                            score=point.score,
                            metadata={"id": str(point.id)}
                        )
                    )

            logger.info(f"Retrieved {len(retrieval_results)} results")
            return retrieval_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise RuntimeError(f"Search failed: {e}") from e

    @property
    def retriever_type(self) -> str:
        """Get the type/name of this retriever.

        Returns:
            str: Retriever type
        """
        return "standard"
