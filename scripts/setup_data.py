"""Script to download and prepare SQuAD dataset."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag_bq.data import load_squad_contexts
from rag_bq.utils import setup_logging, get_logger

logger = get_logger(__name__)


def main() -> None:
    """Main function to setup data."""
    setup_logging()

    logger.info("=" * 80)
    logger.info("Setting up SQuAD dataset")
    logger.info("=" * 80)

    try:
        # Load contexts
        logger.info("Loading SQuAD dataset contexts...")
        contexts = load_squad_contexts(unique_only=True)

        logger.info(f"✓ Successfully loaded {len(contexts)} unique contexts")
        logger.info("=" * 80)
        logger.info("Data setup complete!")
        logger.info("=" * 80)

        # Print sample context
        if contexts:
            logger.info(f"\nSample context:\n{contexts[0][:200]}...\n")

    except Exception as e:
        logger.error(f"✗ Failed to setup data: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
