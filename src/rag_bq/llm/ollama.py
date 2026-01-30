"""Ollama LLM wrapper."""

from llama_index.llms.ollama import Ollama

from rag_bq.config import LLMSettings, get_settings
from rag_bq.utils import get_logger

logger = get_logger(__name__)


class OllamaLLM:
    """Wrapper for Ollama LLM."""

    def __init__(
        self,
        model_name: str | None = None,
        base_url: str | None = None,
        request_timeout: float | None = None,
        settings: LLMSettings | None = None
    ) -> None:
        """Initialize Ollama LLM.

        Args:
            model_name: Ollama model name. If None, uses settings.
            base_url: Ollama server URL. If None, uses settings.
            request_timeout: Request timeout in seconds. If None, uses settings.
            settings: Optional LLM settings. If None, uses global settings.
        """
        if settings is None:
            settings = get_settings().llm

        self._model_name = model_name or settings.model_name
        self._base_url = base_url or settings.base_url
        self._request_timeout = request_timeout or settings.request_timeout

        logger.info(f"Initializing Ollama LLM: {self._model_name}")
        self._llm = self._setup_llm()

    def _setup_llm(self) -> Ollama:
        """Set up the Ollama LLM instance.

        Returns:
            Ollama: Configured Ollama instance

        Raises:
            RuntimeError: If LLM setup fails
        """
        try:
            llm = Ollama(
                model=self._model_name,
                base_url=self._base_url,
                request_timeout=self._request_timeout
            )
            logger.info(f"Ollama LLM initialized successfully")
            return llm
        except Exception as e:
            logger.error(f"Failed to initialize Ollama LLM: {e}")
            raise RuntimeError(f"Failed to initialize Ollama LLM: {e}") from e

    def complete(self, prompt: str) -> str:
        """Generate a completion for the given prompt.

        Args:
            prompt: Input prompt string

        Returns:
            str: Generated completion text

        Raises:
            ValueError: If prompt is empty
            RuntimeError: If completion fails
        """
        if not prompt or not prompt.strip():
            raise ValueError("prompt cannot be empty")

        try:
            logger.debug(f"Generating completion for prompt: {prompt[:100]}...")
            response = self._llm.complete(prompt)

            # Extract text from response
            if hasattr(response, "text"):
                completion_text = response.text
            elif isinstance(response, dict) and "text" in response:
                completion_text = response["text"]
            else:
                completion_text = str(response)

            logger.debug(f"Generated completion: {completion_text[:100]}...")
            return completion_text

        except Exception as e:
            logger.error(f"Failed to generate completion: {e}")
            raise RuntimeError(f"Failed to generate completion: {e}") from e

    @property
    def model_name(self) -> str:
        """Get the model name.

        Returns:
            str: Model name
        """
        return self._model_name

    @property
    def base_url(self) -> str:
        """Get the base URL.

        Returns:
            str: Base URL
        """
        return self._base_url
