"""LLM provider abstraction and implementations."""

import os
from abc import ABC, abstractmethod
from typing import List, Optional

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate text completion from prompt."""
        pass

    @abstractmethod
    def generate_batch(
        self,
        prompts: List[str],
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> List[str]:
        """Generate completions for multiple prompts."""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI API provider."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4",
        timeout: int = 60,
    ) -> None:
        """
        Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model name (e.g., gpt-4, gpt-3.5-turbo)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided and OPENAI_API_KEY not set")

        self.model = model
        self.timeout = timeout
        self.client = OpenAI(api_key=self.api_key, timeout=timeout)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate text completion from prompt with retry logic."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message.content or ""

    def generate_batch(
        self,
        prompts: List[str],
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> List[str]:
        """Generate completions for multiple prompts sequentially."""
        return [
            self.generate(prompt, system, temperature, max_tokens) for prompt in prompts
        ]


class AzureOpenAIProvider(LLMProvider):
    """Azure OpenAI API provider."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        model: str = "gpt-4",
        timeout: int = 60,
    ) -> None:
        """Initialize Azure OpenAI provider."""
        from openai import AzureOpenAI

        self.api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
        self.endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")

        if not self.api_key or not self.endpoint:
            raise ValueError("Azure OpenAI credentials not provided")

        self.model = model
        self.timeout = timeout
        self.client = AzureOpenAI(
            api_key=self.api_key,
            api_version="2024-02-01",
            azure_endpoint=self.endpoint,
            timeout=timeout,
        )

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """Generate text completion from prompt."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message.content or ""

    def generate_batch(
        self,
        prompts: List[str],
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> List[str]:
        """Generate completions for multiple prompts."""
        return [
            self.generate(prompt, system, temperature, max_tokens) for prompt in prompts
        ]


def create_llm_provider(
    provider: str = "openai",
    model: str = "gpt-4",
    **kwargs: dict,
) -> LLMProvider:
    """
    Factory function to create LLM provider.

    Args:
        provider: Provider name (openai, azure)
        model: Model name
        **kwargs: Additional provider-specific arguments

    Returns:
        LLMProvider instance
    """
    if provider == "openai":
        return OpenAIProvider(model=model, **kwargs)
    elif provider == "azure":
        return AzureOpenAIProvider(model=model, **kwargs)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")
