"""Script to run queries and compare retrievers."""

import sys
from pathlib import Path
import time
from typing import List, Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_bq.embeddings import HuggingFaceEmbedder
from rag_bq.vector_stores import QdrantStandardVectorStore, QdrantBinaryQuantizedVectorStore
from rag_bq.retrievers import StandardRetriever, BinaryQuantizedRetriever
from rag_bq.rag import RAGPipeline
from rag_bq.llm import OllamaLLM
from rag_bq.utils import setup_logging, get_logger, get_global_tracker, reset_global_tracker

logger = get_logger(__name__)


def query_standard_cli() -> None:
    """CLI function to query using standard retriever."""
    if len(sys.argv) < 2:
        print("Usage: poetry run query-standard <your question>")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    query_with_retriever(query, use_bq=False)


def query_bq_cli() -> None:
    """CLI function to query using binary quantized retriever."""
    if len(sys.argv) < 2:
        print("Usage: poetry run query-bq <your question>")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    query_with_retriever(query, use_bq=True)


def query_compare_cli() -> None:
    """CLI function to compare both retrievers."""
    if len(sys.argv) < 2:
        print("Usage: poetry run query-compare <your question>")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    compare_retrievers(query)


def query_with_retriever(query: str, use_bq: bool = False) -> None:
    """Query using specified retriever.

    Args:
        query: Query string
        use_bq: Whether to use binary quantized retriever
    """
    setup_logging()

    retriever_name = "Binary Quantized" if use_bq else "Standard"
    logger.info("=" * 80)
    logger.info(f"Querying with {retriever_name} Retriever")
    logger.info("=" * 80)

    try:
        # Initialize components
        logger.info("Initializing components...")
        embedder = HuggingFaceEmbedder()

        if use_bq:
            vector_store = QdrantBinaryQuantizedVectorStore()
            retriever = BinaryQuantizedRetriever(vector_store, embedder)
        else:
            vector_store = QdrantStandardVectorStore()
            retriever = StandardRetriever(vector_store, embedder)

        llm = OllamaLLM()
        rag = RAGPipeline(retriever, llm)

        logger.info(f"✓ Components initialized")

        # Execute query
        logger.info(f"\nQuery: {query}")
        logger.info("-" * 80)

        response = rag.query(query)

        # Display results
        logger.info(f"\n{'=' * 80}")
        logger.info("ANSWER")
        logger.info("=" * 80)
        print(f"\n{response.answer}\n")

        logger.info("=" * 80)
        logger.info(f"Retrieved {len(response.retrieved_contexts)} contexts")
        logger.info("=" * 80)

        for i, result in enumerate(response.retrieved_contexts, 1):
            logger.info(f"\nContext {i} (score: {result.score:.4f}):")
            logger.info(f"{result.context[:200]}...")

    except Exception as e:
        logger.error(f"✗ Query failed: {e}")
        sys.exit(1)


def compare_retrievers(query: str) -> None:
    """Compare both retrievers on the same query.

    Args:
        query: Query string
    """
    setup_logging()

    logger.info("=" * 80)
    logger.info("Comparing Standard vs Binary Quantized Retrievers")
    logger.info("=" * 80)

    try:
        # Initialize components
        logger.info("Initializing components...")
        embedder = HuggingFaceEmbedder()

        # Standard retriever
        vector_store_std = QdrantStandardVectorStore()
        retriever_std = StandardRetriever(vector_store_std, embedder)

        # Binary quantized retriever
        vector_store_bq = QdrantBinaryQuantizedVectorStore()
        retriever_bq = BinaryQuantizedRetriever(vector_store_bq, embedder)

        llm = OllamaLLM()

        logger.info("✓ Components initialized")
        logger.info(f"\nQuery: {query}\n")

        # Query with standard retriever
        logger.info("=" * 80)
        logger.info("STANDARD RETRIEVER")
        logger.info("=" * 80)

        rag_std = RAGPipeline(retriever_std, llm)
        start_std = time.time()
        response_std = rag_std.query(query)
        time_std = time.time() - start_std

        print(f"\nAnswer:\n{response_std.answer}\n")
        logger.info(f"Time: {time_std:.4f} seconds")
        logger.info(f"Retrieved: {len(response_std.retrieved_contexts)} contexts")

        # Query with binary quantized retriever
        logger.info("\n" + "=" * 80)
        logger.info("BINARY QUANTIZED RETRIEVER")
        logger.info("=" * 80)

        rag_bq = RAGPipeline(retriever_bq, llm)
        start_bq = time.time()
        response_bq = rag_bq.query(query)
        time_bq = time.time() - start_bq

        print(f"\nAnswer:\n{response_bq.answer}\n")
        logger.info(f"Time: {time_bq:.4f} seconds")
        logger.info(f"Retrieved: {len(response_bq.retrieved_contexts)} contexts")

        # Comparison
        logger.info("\n" + "=" * 80)
        logger.info("COMPARISON")
        logger.info("=" * 80)
        speedup = time_std / time_bq if time_bq > 0 else 0
        logger.info(f"Standard time:    {time_std:.4f}s")
        logger.info(f"BQ time:          {time_bq:.4f}s")
        logger.info(f"Speedup:          {speedup:.2f}x")

    except Exception as e:
        logger.error(f"✗ Comparison failed: {e}")
        sys.exit(1)


def benchmark_cli() -> None:
    """Run benchmark comparing both retrievers."""
    setup_logging()

    logger.info("=" * 80)
    logger.info("Running Retriever Benchmark")
    logger.info("=" * 80)

    # Sample queries from SQuAD domain
    queries = [
        "What is the capital of France?",
        "Who invented the telephone?",
        "When did World War 2 end?",
        "What is photosynthesis?",
        "Who wrote Romeo and Juliet?",
    ]

    try:
        # Initialize components
        logger.info("Initializing components...")
        embedder = HuggingFaceEmbedder()

        vector_store_std = QdrantStandardVectorStore()
        retriever_std = StandardRetriever(vector_store_std, embedder)

        vector_store_bq = QdrantBinaryQuantizedVectorStore()
        retriever_bq = BinaryQuantizedRetriever(vector_store_bq, embedder)

        logger.info("✓ Components initialized\n")

        # Run benchmark
        results_std: List[float] = []
        results_bq: List[float] = []

        for i, query in enumerate(queries, 1):
            logger.info(f"Query {i}/{len(queries)}: {query}")

            # Standard
            start = time.time()
            retriever_std.search(query)
            time_std = time.time() - start
            results_std.append(time_std)

            # Binary quantized
            start = time.time()
            retriever_bq.search(query)
            time_bq = time.time() - start
            results_bq.append(time_bq)

            logger.info(f"  Standard: {time_std:.4f}s | BQ: {time_bq:.4f}s")

        # Summary
        avg_std = sum(results_std) / len(results_std)
        avg_bq = sum(results_bq) / len(results_bq)
        avg_speedup = avg_std / avg_bq if avg_bq > 0 else 0

        logger.info("\n" + "=" * 80)
        logger.info("BENCHMARK RESULTS")
        logger.info("=" * 80)
        logger.info(f"Queries tested:        {len(queries)}")
        logger.info(f"Avg Standard time:     {avg_std:.4f}s")
        logger.info(f"Avg BQ time:           {avg_bq:.4f}s")
        logger.info(f"Avg Speedup:           {avg_speedup:.2f}x")
        logger.info(f"Min Standard time:     {min(results_std):.4f}s")
        logger.info(f"Min BQ time:           {min(results_bq):.4f}s")
        logger.info(f"Max Standard time:     {max(results_std):.4f}s")
        logger.info(f"Max BQ time:           {max(results_bq):.4f}s")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"✗ Benchmark failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "benchmark":
        benchmark_cli()
    else:
        print("Usage: python run_comparison.py benchmark")
        print("Or use: poetry run benchmark")
