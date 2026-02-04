"""RAG Binary Quantization - Production RAG system with binary quantization support."""

__version__ = "0.1.0"

from rag_bq.config import get_settings, Settings
from rag_bq.utils import setup_logging

# Setup logging on import
setup_logging()

__all__ = [
    "__version__",
    "get_settings",
    "Settings",
    "setup_logging",
]
