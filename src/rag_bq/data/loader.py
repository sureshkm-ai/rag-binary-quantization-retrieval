"""Data loading utilities for SQuAD dataset."""

from typing import List, Tuple
from datasets import load_dataset

from rag_bq.config import DataSettings, get_settings
from rag_bq.utils import get_logger

logger = get_logger(__name__)


class SQuADDataLoader:
    """Loader for SQuAD dataset."""

    def __init__(
        self,
        dataset_name: str | None = None,
        dataset_split: str | None = None,
        settings: DataSettings | None = None
    ) -> None:
        """Initialize SQuAD data loader.

        Args:
            dataset_name: HuggingFace dataset name. If None, uses settings.
            dataset_split: Dataset split to load. If None, uses settings.
            settings: Optional data settings. If None, uses global settings.
        """
        if settings is None:
            settings = get_settings().data

        self._dataset_name = dataset_name or settings.dataset_name
        self._dataset_split = dataset_split or settings.dataset_split
        self._settings = settings

        logger.info(
            f"Initialized SQuAD data loader: {self._dataset_name} ({self._dataset_split})"
        )

    def load_contexts(self, unique_only: bool = True) -> List[str]:
        """Load contexts from SQuAD dataset.

        Args:
            unique_only: Whether to return only unique contexts

        Returns:
            List[str]: List of context strings

        Raises:
            RuntimeError: If dataset loading fails
        """
        logger.info(f"Loading {self._dataset_name} dataset ({self._dataset_split} split)...")

        try:
            # Load dataset
            dataset = load_dataset(self._dataset_name)

            # Extract contexts from the specified split
            data = [item["context"] for item in dataset[self._dataset_split]]

            if unique_only:
                # Get unique contexts
                contexts = list(set(data))
                logger.info(
                    f"Loaded {len(data)} total contexts, {len(contexts)} unique contexts"
                )
            else:
                contexts = data
                logger.info(f"Loaded {len(contexts)} contexts")

            return contexts

        except Exception as e:
            logger.error(f"Failed to load dataset: {e}")
            raise RuntimeError(f"Failed to load dataset: {e}") from e

    def load_qa_pairs(self) -> List[Tuple[str, str, str]]:
        """Load question-answer pairs with contexts from SQuAD.

        Returns:
            List[Tuple[str, str, str]]: List of (question, answer, context) tuples

        Raises:
            RuntimeError: If dataset loading fails
        """
        logger.info(f"Loading Q&A pairs from {self._dataset_name}...")

        try:
            dataset = load_dataset(self._dataset_name)

            qa_pairs = []
            for item in dataset[self._dataset_split]:
                question = item["question"]
                context = item["context"]

                # Extract first answer if available
                if item["answers"]["text"]:
                    answer = item["answers"]["text"][0]
                    qa_pairs.append((question, answer, context))

            logger.info(f"Loaded {len(qa_pairs)} Q&A pairs")
            return qa_pairs

        except Exception as e:
            logger.error(f"Failed to load Q&A pairs: {e}")
            raise RuntimeError(f"Failed to load Q&A pairs: {e}") from e


def load_squad_contexts(
    unique_only: bool = True,
    dataset_name: str | None = None,
    dataset_split: str | None = None
) -> List[str]:
    """Convenience function to load SQuAD contexts.

    Args:
        unique_only: Whether to return only unique contexts
        dataset_name: HuggingFace dataset name. If None, uses settings.
        dataset_split: Dataset split to load. If None, uses settings.

    Returns:
        List[str]: List of context strings

    Raises:
        RuntimeError: If dataset loading fails
    """
    loader = SQuADDataLoader(
        dataset_name=dataset_name,
        dataset_split=dataset_split
    )
    return loader.load_contexts(unique_only=unique_only)
