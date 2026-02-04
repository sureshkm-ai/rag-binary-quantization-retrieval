"""Tests for batching utilities."""

import pytest
from rag_bq.utils.batching import batch_iterate, calculate_num_batches


def test_batch_iterate_basic():
    """Test basic batch iteration."""
    data = [1, 2, 3, 4, 5]
    batches = list(batch_iterate(data, 2))

    assert len(batches) == 3
    assert batches[0] == [1, 2]
    assert batches[1] == [3, 4]
    assert batches[2] == [5]


def test_batch_iterate_exact_division():
    """Test batch iteration with exact division."""
    data = [1, 2, 3, 4]
    batches = list(batch_iterate(data, 2))

    assert len(batches) == 2
    assert batches[0] == [1, 2]
    assert batches[1] == [3, 4]


def test_batch_iterate_single_batch():
    """Test batch iteration with single batch."""
    data = [1, 2, 3]
    batches = list(batch_iterate(data, 10))

    assert len(batches) == 1
    assert batches[0] == [1, 2, 3]


def test_batch_iterate_invalid_size():
    """Test batch iteration with invalid batch size."""
    with pytest.raises(ValueError, match="batch_size must be >= 1"):
        list(batch_iterate([1, 2, 3], 0))


def test_calculate_num_batches():
    """Test batch count calculation."""
    assert calculate_num_batches(100, 32) == 4
    assert calculate_num_batches(96, 32) == 3
    assert calculate_num_batches(50, 50) == 1
    assert calculate_num_batches(0, 32) == 0


def test_calculate_num_batches_invalid():
    """Test batch count with invalid batch size."""
    with pytest.raises(ValueError, match="batch_size must be >= 1"):
        calculate_num_batches(100, 0)
