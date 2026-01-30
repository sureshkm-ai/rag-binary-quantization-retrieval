"""Script to build vector store indexes."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_bq.data import load_squad_contexts
from rag_bq.embeddings import HuggingFaceEmbedder
from rag_bq.vector_stores import QdrantStandardVectorStore, QdrantBinaryQuantizedVectorStore
from rag_bq.utils import setup_logging, get_logger

logger = get_logger(__name__)


def build_standard() -> None:
    """Build standard vector store index."""
    setup_logging()

    logger.info("=" * 80)
    logger.info("Building STANDARD vector store index")
    logger.info("=" * 80)

    try:
        # Load data
        logger.info("Loading SQuAD dataset...")
        contexts = load_squad_contexts(unique_only=True)
        logger.info(f"✓ Loaded {len(contexts)} unique contexts")

        # Initialize embedder
        logger.info("Initializing embedder...")
        embedder = HuggingFaceEmbedder()
        logger.info(f"✓ Embedder initialized: {embedder.model_name}")

        # Generate embeddings
        logger.info("Generating embeddings...")
        embeddings = embedder.embed_corpus(contexts, show_progress=True)
        logger.info(f"✓ Generated {len(embeddings)} embeddings")

        # Initialize vector store
        logger.info("Initializing standard vector store...")
        vector_store = QdrantStandardVectorStore()
        logger.info(f"✓ Vector store initialized: {vector_store.collection_name}")

        # Create collection
        logger.info("Creating collection...")
        vector_store.create_collection()
        logger.info("✓ Collection created")

        # Ingest data
        logger.info("Ingesting data...")
        vector_store.ingest_data(contexts, embeddings)
        logger.info("✓ Data ingested successfully")

        logger.info("=" * 80)
        logger.info("✓ Standard index built successfully!")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"✗ Failed to build standard index: {e}")
        sys.exit(1)


def build_bq() -> None:
    """Build binary quantized vector store index."""
    setup_logging()

    logger.info("=" * 80)
    logger.info("Building BINARY QUANTIZED vector store index")
    logger.info("=" * 80)

    try:
        # Load data
        logger.info("Loading SQuAD dataset...")
        contexts = load_squad_contexts(unique_only=True)
        logger.info(f"✓ Loaded {len(contexts)} unique contexts")

        # Initialize embedder
        logger.info("Initializing embedder...")
        embedder = HuggingFaceEmbedder()
        logger.info(f"✓ Embedder initialized: {embedder.model_name}")

        # Generate embeddings
        logger.info("Generating embeddings...")
        embeddings = embedder.embed_corpus(contexts, show_progress=True)
        logger.info(f"✓ Generated {len(embeddings)} embeddings")

        # Initialize vector store
        logger.info("Initializing binary quantized vector store...")
        vector_store = QdrantBinaryQuantizedVectorStore()
        logger.info(f"✓ Vector store initialized: {vector_store.collection_name}")

        # Create collection
        logger.info("Creating collection with binary quantization...")
        vector_store.create_collection()
        logger.info("✓ Collection created")

        # Ingest data
        logger.info("Ingesting data...")
        vector_store.ingest_data(contexts, embeddings)
        logger.info("✓ Data ingested successfully")

        logger.info("=" * 80)
        logger.info("✓ Binary quantized index built successfully!")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"✗ Failed to build binary quantized index: {e}")
        sys.exit(1)


def build_all() -> None:
    """Build both standard and binary quantized indexes."""
    setup_logging()

    logger.info("=" * 80)
    logger.info("Building BOTH vector store indexes")
    logger.info("=" * 80)

    try:
        # Load data once
        logger.info("Loading SQuAD dataset...")
        contexts = load_squad_contexts(unique_only=True)
        logger.info(f"✓ Loaded {len(contexts)} unique contexts")

        # Initialize embedder once
        logger.info("Initializing embedder...")
        embedder = HuggingFaceEmbedder()
        logger.info(f"✓ Embedder initialized: {embedder.model_name}")

        # Generate embeddings once
        logger.info("Generating embeddings...")
        embeddings = embedder.embed_corpus(contexts, show_progress=True)
        logger.info(f"✓ Generated {len(embeddings)} embeddings")

        # Build standard index
        logger.info("\n" + "=" * 80)
        logger.info("Building STANDARD index...")
        logger.info("=" * 80)
        vector_store_std = QdrantStandardVectorStore()
        vector_store_std.create_collection()
        vector_store_std.ingest_data(contexts, embeddings)
        logger.info("✓ Standard index built successfully")

        # Build binary quantized index
        logger.info("\n" + "=" * 80)
        logger.info("Building BINARY QUANTIZED index...")
        logger.info("=" * 80)
        vector_store_bq = QdrantBinaryQuantizedVectorStore()
        vector_store_bq.create_collection()
        vector_store_bq.ingest_data(contexts, embeddings)
        logger.info("✓ Binary quantized index built successfully")

        logger.info("\n" + "=" * 80)
        logger.info("✓ Both indexes built successfully!")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"✗ Failed to build indexes: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "standard":
            build_standard()
        elif command == "bq":
            build_bq()
        elif command == "all":
            build_all()
        else:
            print(f"Unknown command: {command}")
            print("Usage: python build_indexes.py [standard|bq|all]")
            sys.exit(1)
    else:
        build_all()
