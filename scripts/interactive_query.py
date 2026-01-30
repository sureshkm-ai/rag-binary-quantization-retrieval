"""Interactive CLI for querying the RAG system."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_bq.embeddings import HuggingFaceEmbedder
from rag_bq.vector_stores import QdrantStandardVectorStore, QdrantBinaryQuantizedVectorStore
from rag_bq.retrievers import StandardRetriever, BinaryQuantizedRetriever
from rag_bq.rag import RAGPipeline
from rag_bq.llm import OllamaLLM
from rag_bq.utils import setup_logging, get_logger

logger = get_logger(__name__)


def main() -> None:
    """Interactive query loop."""
    setup_logging()

    print("=" * 80)
    print("RAG INTERACTIVE QUERY SYSTEM")
    print("=" * 80)

    # Initialize components
    print("\nInitializing components...")
    try:
        embedder = HuggingFaceEmbedder()

        # Ask user which retriever to use
        print("\nSelect retriever:")
        print("  1. Standard (slower, more accurate)")
        print("  2. Binary Quantized (faster)")
        print("  3. Both (compare side-by-side)")

        choice = input("\nEnter choice (1-3, default=2): ").strip() or "2"

        if choice == "1":
            vector_store = QdrantStandardVectorStore()
            retriever = StandardRetriever(vector_store, embedder)
            retriever_name = "Standard"
            compare_mode = False
        elif choice == "3":
            # Setup both for comparison
            vector_store_std = QdrantStandardVectorStore()
            retriever_std = StandardRetriever(vector_store_std, embedder)
            vector_store_bq = QdrantBinaryQuantizedVectorStore()
            retriever_bq = BinaryQuantizedRetriever(vector_store_bq, embedder)
            retriever_name = "Both"
            compare_mode = True
        else:  # Default to BQ
            vector_store = QdrantBinaryQuantizedVectorStore()
            retriever = BinaryQuantizedRetriever(vector_store, embedder)
            retriever_name = "Binary Quantized"
            compare_mode = False

        llm = OllamaLLM()

        print(f"✓ Components initialized (using {retriever_name} retriever)")

    except Exception as e:
        print(f"\n✗ Failed to initialize: {e}")
        sys.exit(1)

    # Interactive loop
    print("\n" + "=" * 80)
    print("Ready! Enter your questions (or 'quit' to exit)")
    print("=" * 80)

    while True:
        try:
            # Get query
            print()
            query = input("Query: ").strip()

            if not query:
                continue

            if query.lower() in ["quit", "exit", "q"]:
                print("\nGoodbye!")
                break

            print("-" * 80)

            if compare_mode:
                # Compare both retrievers
                print("\n[STANDARD RETRIEVER]")
                rag_std = RAGPipeline(retriever_std, llm)
                response_std = rag_std.query(query)
                print(f"\nAnswer:\n{response_std.answer}")

                print("\n" + "-" * 80)
                print("\n[BINARY QUANTIZED RETRIEVER]")
                rag_bq = RAGPipeline(retriever_bq, llm)
                response_bq = rag_bq.query(query)
                print(f"\nAnswer:\n{response_bq.answer}")

            else:
                # Single retriever
                rag = RAGPipeline(retriever, llm)
                response = rag.query(query)

                print(f"\nAnswer:\n{response.answer}")

                # Show retrieved contexts
                show_contexts = input("\nShow retrieved contexts? (y/N): ").strip().lower()
                if show_contexts == 'y':
                    print("\n" + "-" * 80)
                    print("RETRIEVED CONTEXTS")
                    print("-" * 80)
                    for i, result in enumerate(response.retrieved_contexts, 1):
                        print(f"\n[{i}] Score: {result.score:.4f}")
                        print(f"{result.context[:300]}...")

            print("\n" + "=" * 80)

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n✗ Error: {e}")
            logger.exception("Query failed")


if __name__ == "__main__":
    main()
