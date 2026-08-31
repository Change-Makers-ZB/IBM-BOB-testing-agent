"""
AnalysisStage ABC — contract for pluggable pipeline execution stages.

Every pipeline phase (AST parse, Symbol Indexing, Dependency Graph, etc.)
implements this interface, ensuring consistent execution, progress tracking,
and error handling.
"""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class StageContext:
    """Input context passed to an AnalysisStage execution call."""

    scan_id: uuid.UUID
    repository_id: uuid.UUID
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class StageResult:
    """Outcome report returned by an AnalysisStage."""

    stage_name: str
    success: bool
    processed_count: int = 0
    failed_count: int = 0
    duration_seconds: float = 0.0
    error_message: str | None = None
    stage_metadata: dict[str, Any] = field(default_factory=dict)


class AnalysisStage(ABC):
    """Abstract Base Class for analysis pipeline stages."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Canonical stage identifier matching ScanStage enum value."""
        ...

    @property
    @abstractmethod
    def version(self) -> str:
        """Semantic version of this stage implementation."""
        ...

    @property
    def dependencies(self) -> list[str]:
        """Names of prerequisite stages that must complete before this stage."""
        return []

    @abstractmethod
    async def execute(self, context: StageContext) -> StageResult:
        """Execute the stage asynchronously.

        Must handle per-item errors internally without failing the entire stage
        unless a unrecoverable stage-level failure occurs.
        """
        ...
