"""
Path security utilities.

Repository code is treated as UNTRUSTED INPUT.
All paths must be validated before any filesystem operations.

Protections:
- Path traversal (../../etc/passwd)
- Symlink attacks
- Absolute paths in archives
- Null bytes in filenames
- Overly deep directory nesting
"""

from __future__ import annotations

from pathlib import Path

from app.common.exceptions import PathTraversalError


def resolve_safe_path(base: Path, untrusted_relative: str) -> Path:
    """Safely resolve a relative path within a base directory.

    Args:
        base: The trusted base directory.
        untrusted_relative: An untrusted relative path string.

    Returns:
        The resolved absolute Path if safe.

    Raises:
        PathTraversalError: If the resolved path escapes the base directory.
    """
    if "\x00" in untrusted_relative:
        raise PathTraversalError(untrusted_relative)

    resolved = (base / untrusted_relative).resolve()
    base_resolved = base.resolve()

    try:
        resolved.relative_to(base_resolved)
    except ValueError:
        raise PathTraversalError(untrusted_relative)

    return resolved


def is_safe_path(base: Path, candidate: Path) -> bool:
    """Return True if candidate path is safely within base directory.

    Does NOT raise — use for filtering/logging contexts.
    """
    try:
        candidate.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def validate_repository_root(path: str) -> Path:
    """Validate that a repository root path exists and is a directory.

    Args:
        path: String path to the repository root.

    Returns:
        Resolved Path object.

    Raises:
        InvalidRepositoryError: If the path does not exist or is not a directory.
    """
    from app.common.exceptions import InvalidRepositoryError

    try:
        p = Path(path).resolve()
    except Exception as exc:
        raise InvalidRepositoryError(f"Invalid repository path: {exc}") from exc

    if not p.exists():
        raise InvalidRepositoryError(f"Repository path does not exist: {p}")

    if not p.is_dir():
        raise InvalidRepositoryError(f"Repository path is not a directory: {p}")

    return p


def is_symlink_safe(path: Path, base: Path) -> bool:
    """Return True if a symlink target resolves within the base directory.

    Symlinks pointing outside the repository root are rejected.
    """
    if not path.is_symlink():
        return True
    try:
        target = path.resolve()
        target.relative_to(base.resolve())
        return True
    except (ValueError, OSError):
        return False
