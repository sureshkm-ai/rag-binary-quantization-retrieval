"""Data loading package."""

from rag_bq.data.loader import SQuADDataLoader, load_squad_contexts

__all__ = [
    "SQuADDataLoader",
    "load_squad_contexts",
]
