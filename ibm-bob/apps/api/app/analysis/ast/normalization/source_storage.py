"""
LocalSourceStorage — reads source file bytes from the local filesystem.

Provides a thin abstraction over file I/O so future phases can swap in
S3, Azure Blob, or IBM Cloud Object Storage without touching parser code.
"""

from __future__ import annotations

from pathlib import Path

import structlog

from app.common.security import is_safe_path

log = structlog.get_logger(__name__)


class SourceStorage:
    """Protocol for source file content retrieval.

    Future implementations: S3SourceStorage, AzureBlobStorage.
    """

    def read(self, absolute_path: str, repository_root: str | None = None) -> bytes:
        raise NotImplementedError


class LocalSourceStorage(SourceStorage):
    """Reads source file bytes from the local filesystem.

    Validates that the path is within the repository root before reading.
    Never executes the file — pure byte read only.
    """

    def read(self, absolute_path: str, repository_root: str | None = None) -> bytes:
        """Read and return the raw bytes of a source file.

        Args:
            absolute_path: Full path to the file.
            repository_root: If provided, validates path is within root.

        Raises:
            OSError: If the file cannot be read.
            ValueError: If the path escapes the repository root.
        """
        path = Path(absolute_path)

        if repository_root is not None:
            root = Path(repository_root)
            if not is_safe_path(root, path):
                raise ValueError(
                    f"Path {absolute_path!r} is outside repository root {repository_root!r}"
                )

        return path.read_bytes()
