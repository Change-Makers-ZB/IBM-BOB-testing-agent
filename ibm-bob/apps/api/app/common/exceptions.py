"""
Domain exceptions for IBM BOB.

All domain-specific errors live here. Routes catch these and return
appropriate HTTP responses. Never expose internal details to clients.
"""

from __future__ import annotations


class IBMBobError(Exception):
    """Base exception for all IBM BOB errors."""


class ProjectNotFoundError(IBMBobError):
    """Raised when a project cannot be found."""

    def __init__(self, project_id: str) -> None:
        super().__init__(f"Project not found: {project_id}")
        self.project_id = project_id


class RepositoryNotFoundError(IBMBobError):
    """Raised when a repository cannot be found."""

    def __init__(self, repository_id: str) -> None:
        super().__init__(f"Repository not found: {repository_id}")
        self.repository_id = repository_id


class ScanNotFoundError(IBMBobError):
    """Raised when a scan cannot be found."""

    def __init__(self, scan_id: str) -> None:
        super().__init__(f"Scan not found: {scan_id}")
        self.scan_id = scan_id


class InvalidRepositoryError(IBMBobError):
    """Raised when a repository path or configuration is invalid."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class RepositoryTooLargeError(IBMBobError):
    """Raised when a repository exceeds configured size limits."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class UnsupportedRepositoryError(IBMBobError):
    """Raised when a repository source type is not yet supported."""

    def __init__(self, source_type: str) -> None:
        super().__init__(f"Repository source type not supported: {source_type}")
        self.source_type = source_type


class IngestionError(IBMBobError):
    """Raised when the ingestion pipeline encounters an unrecoverable error."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class PathTraversalError(IBMBobError):
    """Raised when a path traversal attack is detected."""

    def __init__(self, path: str) -> None:
        super().__init__(f"Path traversal detected: {path}")
        self.path = path


class FileTooLargeError(IBMBobError):
    """Raised when a single file exceeds the maximum allowed size."""

    def __init__(self, path: str, size_bytes: int, max_bytes: int) -> None:
        super().__init__(
            f"File too large: {path} ({size_bytes} bytes > {max_bytes} bytes limit)"
        )
        self.path = path
        self.size_bytes = size_bytes
        self.max_bytes = max_bytes
