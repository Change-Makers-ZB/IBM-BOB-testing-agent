"""
ParseRequest — input to a language parser.

Wraps the source bytes and context metadata needed to parse a single file.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ParseRequest:
    """Input to a LanguageParser.parse() call.

    Attributes:
        file_id: Database ID of the FileRecord being parsed.
        absolute_path: Filesystem path (used for diagnostics/logging only — never executed).
        relative_path: Path relative to repository root.
        source_bytes: Raw source content. Must be read safely before constructing.
        language: Canonical language name (e.g., "Python").
        sha256: SHA-256 hash of source_bytes for incremental analysis decisions.
        max_file_size_bytes: Enforced limit — parser must reject if exceeded.
    """

    file_id: str
    absolute_path: str
    relative_path: str
    source_bytes: bytes
    language: str
    sha256: str | None = None
    max_file_size_bytes: int = 10_485_760  # 10 MB default
