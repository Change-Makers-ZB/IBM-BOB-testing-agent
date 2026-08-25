"""
File hashing utilities.

Computes SHA-256 checksums for files using streaming reads
to avoid loading large files into memory.
"""

from __future__ import annotations

import hashlib
from pathlib import Path


def compute_sha256(path: Path, chunk_size: int = 65536) -> str:
    """Compute the SHA-256 hash of a file.

    Args:
        path: Path to the file to hash.
        chunk_size: Read buffer size in bytes (default 64 KB).

    Returns:
        Lowercase hex-encoded SHA-256 digest string.

    Raises:
        OSError: If the file cannot be read.
    """
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


def compute_sha256_bytes(data: bytes) -> str:
    """Compute the SHA-256 hash of an in-memory byte string.

    Args:
        data: Bytes to hash.

    Returns:
        Lowercase hex-encoded SHA-256 digest string.
    """
    return hashlib.sha256(data).hexdigest()
