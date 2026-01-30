"""Performance metrics tracking utilities."""

import time
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from contextlib import contextmanager

from rag_bq.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class PerformanceMetrics:
    """Container for performance metrics."""

    operation: str
    duration_seconds: float
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        """String representation of metrics."""
        metadata_str = ", ".join(f"{k}={v}" for k, v in self.metadata.items())
        return f"{self.operation}: {self.duration_seconds:.4f}s ({metadata_str})"


class MetricsTracker:
    """Track and store performance metrics."""

    def __init__(self) -> None:
        """Initialize metrics tracker."""
        self.metrics: list[PerformanceMetrics] = []

    def add_metric(
        self,
        operation: str,
        duration_seconds: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add a performance metric.

        Args:
            operation: Name of the operation
            duration_seconds: Duration in seconds
            metadata: Optional metadata dictionary
        """
        metric = PerformanceMetrics(
            operation=operation,
            duration_seconds=duration_seconds,
            metadata=metadata or {}
        )
        self.metrics.append(metric)
        logger.debug(f"Metric recorded: {metric}")

    def get_metrics(self, operation: Optional[str] = None) -> list[PerformanceMetrics]:
        """Get recorded metrics.

        Args:
            operation: Optional filter by operation name

        Returns:
            list[PerformanceMetrics]: List of metrics
        """
        if operation is None:
            return self.metrics
        return [m for m in self.metrics if m.operation == operation]

    def get_average_duration(self, operation: str) -> float:
        """Get average duration for an operation.

        Args:
            operation: Operation name

        Returns:
            float: Average duration in seconds, or 0.0 if no metrics

        Raises:
            ValueError: If no metrics found for operation
        """
        metrics = self.get_metrics(operation)
        if not metrics:
            raise ValueError(f"No metrics found for operation: {operation}")
        return sum(m.duration_seconds for m in metrics) / len(metrics)

    def clear(self) -> None:
        """Clear all metrics."""
        self.metrics.clear()

    def summary(self) -> Dict[str, Dict[str, Any]]:
        """Get summary statistics for all operations.

        Returns:
            Dict[str, Dict[str, Any]]: Summary statistics by operation
        """
        from collections import defaultdict

        stats: Dict[str, list[float]] = defaultdict(list)

        for metric in self.metrics:
            stats[metric.operation].append(metric.duration_seconds)

        summary = {}
        for operation, durations in stats.items():
            summary[operation] = {
                "count": len(durations),
                "total": sum(durations),
                "avg": sum(durations) / len(durations),
                "min": min(durations),
                "max": max(durations),
            }

        return summary


@contextmanager
def track_time(
    operation: str,
    tracker: Optional[MetricsTracker] = None,
    metadata: Optional[Dict[str, Any]] = None,
    log_result: bool = True
):
    """Context manager to track execution time.

    Args:
        operation: Name of the operation
        tracker: Optional MetricsTracker instance
        metadata: Optional metadata dictionary
        log_result: Whether to log the result

    Yields:
        Dict[str, Any]: Dictionary to store result metadata

    Example:
        >>> tracker = MetricsTracker()
        >>> with track_time("embedding", tracker) as result:
        ...     # Do some work
        ...     result["items_processed"] = 100
    """
    start_time = time.time()
    result_metadata = metadata or {}

    try:
        yield result_metadata
    finally:
        duration = time.time() - start_time

        if tracker:
            tracker.add_metric(operation, duration, result_metadata)

        if log_result:
            logger.info(f"Execution time for {operation}: {duration:.4f} seconds")


# Global metrics tracker instance
_global_tracker: Optional[MetricsTracker] = None


def get_global_tracker() -> MetricsTracker:
    """Get or create global metrics tracker.

    Returns:
        MetricsTracker: Global tracker instance
    """
    global _global_tracker
    if _global_tracker is None:
        _global_tracker = MetricsTracker()
    return _global_tracker


def reset_global_tracker() -> None:
    """Reset the global metrics tracker."""
    global _global_tracker
    _global_tracker = MetricsTracker()
