"""
LocalDirectorySource — RepositorySource implementation for local directories.

Phase 1 implementation. Validates that the given path is a readable
local directory. Does NOT execute any code in the directory.
"""

from __future__ import annotations

from pathlib import Path

from app.common.security import validate_repository_root
from app.ingestion.repository_source import RepositorySource


class LocalDirectorySource(RepositorySource):
    """Repository source backed by a local filesystem directory.

    Args:
        path: Absolute or relative path to the repository root.
    """

    def __init__(self, path: str) -> None:
        self._path_str = path
        self._root: Path | None = None

    @property
    def source_type(self) -> str:
        return "local_directory"

    def validate(self) -> None:
        """Validate that the path exists and is a readable directory.

        Raises:
            InvalidRepositoryError: If the path is invalid.
        """
        self._root = validate_repository_root(self._path_str)

    def get_root_path(self) -> Path:
        """Return the validated root Path.

        Raises:
            RuntimeError: If validate() has not been called first.
        """
        if self._root is None:
            self.validate()
        return self._root  # type: ignore[return-value]
