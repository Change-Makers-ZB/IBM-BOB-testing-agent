"""Common utilities package."""
from app.common.exceptions import (
    FileTooLargeError,
    IBMBobError,
    IngestionError,
    InvalidRepositoryError,
    PathTraversalError,
    ProjectNotFoundError,
    RepositoryNotFoundError,
    RepositoryTooLargeError,
    ScanNotFoundError,
    UnsupportedRepositoryError,
)
from app.common.hashing import compute_sha256, compute_sha256_bytes
from app.common.line_counter import count_lines, is_binary_file
from app.common.security import (
    is_safe_path,
    is_symlink_safe,
    resolve_safe_path,
    validate_repository_root,
)

__all__ = [
    "IBMBobError", "ProjectNotFoundError", "RepositoryNotFoundError", "ScanNotFoundError",
    "InvalidRepositoryError", "RepositoryTooLargeError", "UnsupportedRepositoryError",
    "IngestionError", "PathTraversalError", "FileTooLargeError",
    "compute_sha256", "compute_sha256_bytes",
    "count_lines", "is_binary_file",
    "resolve_safe_path", "is_safe_path", "is_symlink_safe", "validate_repository_root",
]
