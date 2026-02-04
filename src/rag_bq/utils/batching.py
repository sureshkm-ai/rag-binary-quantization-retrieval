"""Batching utilities for processing data in chunks."""

from typing import TypeVar, List, Iterator

T = TypeVar('T')


def batch_iterate(lst: List[T], batch_size: int) -> Iterator[List[T]]:
    """Iterate over a list in batches.

    Args:
        lst: List to iterate over
        batch_size: Size of each batch

    Yields:
        List[T]: Batch of items

    Raises:
        ValueError: If batch_size is less than 1

    Example:
        >>> data = [1, 2, 3, 4, 5]
        >>> for batch in batch_iterate(data, 2):
        ...     print(batch)
        [1, 2]
        [3, 4]
        [5]
    """
    if batch_size < 1:
        raise ValueError(f"batch_size must be >= 1, got {batch_size}")

    for i in range(0, len(lst), batch_size):
        yield lst[i : i + batch_size]


def calculate_num_batches(total_items: int, batch_size: int) -> int:
    """Calculate the number of batches needed.

    Args:
        total_items: Total number of items
        batch_size: Size of each batch

    Returns:
        int: Number of batches needed

    Raises:
        ValueError: If batch_size is less than 1

    Example:
        >>> calculate_num_batches(100, 32)
        4
        >>> calculate_num_batches(96, 32)
        3
    """
    if batch_size < 1:
        raise ValueError(f"batch_size must be >= 1, got {batch_size}")

    return (total_items + batch_size - 1) // batch_size
