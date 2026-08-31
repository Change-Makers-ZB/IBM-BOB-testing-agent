"""
Base LLM Provider Abstraction for Phase 9 ACRE.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class LLMResult:
    """Result of an LLM generation call."""

    answer: str
    certainty: str = "SUPPORTED"
    confidence: float = 0.85
    raw_claims: list[dict[str, Any]] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    model: str = "mock-model"
    provider: str = "mock"
    limitations: list[str] = field(default_factory=list)


class LLMProvider(ABC):
    """Abstract base class for all AI reasoning model providers."""

    @abstractmethod
    async def generate(
        self,
        query: str,
        mode: str,
        evidence_bundle: Any,
        system_prompt: str | None = None,
        constraints: dict[str, Any] | None = None,
    ) -> LLMResult:
        """Generate evidence-grounded response using the target model."""
        pass
