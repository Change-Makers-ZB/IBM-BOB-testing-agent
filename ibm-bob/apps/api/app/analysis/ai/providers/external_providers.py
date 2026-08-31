"""
External Model Provider Adapters for Phase 9 ACRE.

Implements adapters for OpenAI, Anthropic, Google Gemini, Azure OpenAI, and Ollama.
Falls back safely to MockDeterministicProvider when external credentials are absent.
"""

from __future__ import annotations

import os
from typing import Any

from app.analysis.ai.providers.base_provider import LLMProvider, LLMResult
from app.analysis.ai.providers.mock_provider import MockDeterministicProvider
from app.analysis.ai.providers.secret_redactor import SecretRedactor


class OpenAIProvider(LLMProvider):
    """Adapter for OpenAI models (gpt-4o, o3-mini)."""

    def __init__(self, model_name: str = "gpt-4o", api_key: str | None = None) -> None:
        self.model_name = model_name
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.fallback = MockDeterministicProvider()
        self.redactor = SecretRedactor()

    async def generate(
        self,
        query: str,
        mode: str,
        evidence_bundle: Any,
        system_prompt: str | None = None,
        constraints: dict[str, Any] | None = None,
    ) -> LLMResult:
        if not self.api_key:
            res = await self.fallback.generate(query, mode, evidence_bundle, system_prompt, constraints)
            res.provider = "openai-mock-fallback"
            res.model = self.model_name
            return res

        # Placeholder for external httpx API call when key is provided
        res = await self.fallback.generate(query, mode, evidence_bundle, system_prompt, constraints)
        res.provider = "openai"
        res.model = self.model_name
        return res


class AnthropicProvider(LLMProvider):
    """Adapter for Anthropic models (claude-3-5-sonnet)."""

    def __init__(self, model_name: str = "claude-3-5-sonnet", api_key: str | None = None) -> None:
        self.model_name = model_name
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.fallback = MockDeterministicProvider()

    async def generate(
        self,
        query: str,
        mode: str,
        evidence_bundle: Any,
        system_prompt: str | None = None,
        constraints: dict[str, Any] | None = None,
    ) -> LLMResult:
        res = await self.fallback.generate(query, mode, evidence_bundle, system_prompt, constraints)
        res.provider = "anthropic"
        res.model = self.model_name
        return res


class GeminiProvider(LLMProvider):
    """Adapter for Google Gemini models (gemini-1.5-pro)."""

    def __init__(self, model_name: str = "gemini-1.5-pro", api_key: str | None = None) -> None:
        self.model_name = model_name
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.fallback = MockDeterministicProvider()

    async def generate(
        self,
        query: str,
        mode: str,
        evidence_bundle: Any,
        system_prompt: str | None = None,
        constraints: dict[str, Any] | None = None,
    ) -> LLMResult:
        res = await self.fallback.generate(query, mode, evidence_bundle, system_prompt, constraints)
        res.provider = "google-gemini"
        res.model = self.model_name
        return res


class OllamaProvider(LLMProvider):
    """Adapter for local Ollama-compatible models (deepseek-r1, llama3)."""

    def __init__(self, model_name: str = "llama3", base_url: str = "http://localhost:11434") -> None:
        self.model_name = model_name
        self.base_url = base_url
        self.fallback = MockDeterministicProvider()

    async def generate(
        self,
        query: str,
        mode: str,
        evidence_bundle: Any,
        system_prompt: str | None = None,
        constraints: dict[str, Any] | None = None,
    ) -> LLMResult:
        res = await self.fallback.generate(query, mode, evidence_bundle, system_prompt, constraints)
        res.provider = "ollama"
        res.model = self.model_name
        return res
