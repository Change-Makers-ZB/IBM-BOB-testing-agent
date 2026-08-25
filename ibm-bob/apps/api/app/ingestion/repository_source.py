"""
Repository Source abstraction.

Defines the interface for all repository source types.
LocalDirectorySource is the Phase 1 implementation.
Future phases will add GitSource, ZipSource, GitHubSource, etc.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class RepositorySource(ABC):
    """Abstract base for all repository sources.

    A RepositorySource provides a local filesystem path from which
    the ingestion engine can walk and analyze files.

    Implementations must:
    - Validate the source configuration
    - Provide a local root path for file walking
    - Never execute any repository code
    """

    @abstractmethod
    def validate(self) -> None:
        """Validate the source configuration.

        Raises:
            InvalidRepositoryError: If the source is invalid.
        """
        ...

    @abstractmethod
    def get_root_path(self) -> Path:
        """Return the local filesystem path to the repository root."""
        ...

    @property
    @abstractmethod
    def source_type(self) -> str:
        """Return the string identifier for this source type."""
        ...
