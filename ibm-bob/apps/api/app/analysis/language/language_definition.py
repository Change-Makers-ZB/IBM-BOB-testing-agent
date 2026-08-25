"""
LanguageDefinition — describes a programming language for detection.

Each language registers itself with the LanguageRegistry.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LanguageDefinition:
    """Immutable definition of a programming language.

    Attributes:
        name: Canonical language name (e.g., "Python").
        extensions: File extensions associated with this language (e.g., {".py"}).
        filenames: Specific filenames that indicate this language (e.g., {"Makefile"}).
        is_source: True if this is a primary programming language (not markup/config).
        parser_supported: True if a tree-sitter grammar exists (will be True in Phase 2).
        priority: Higher priority wins when multiple languages match the same extension.
    """

    name: str
    extensions: frozenset[str] = field(default_factory=frozenset)
    filenames: frozenset[str] = field(default_factory=frozenset)
    is_source: bool = True
    parser_supported: bool = False
    priority: int = 0

    def matches_path(self, filename: str, extension: str) -> bool:
        """Return True if this language matches the given filename or extension."""
        if filename.lower() in self.filenames:
            return True
        if extension.lower() in self.extensions:
            return True
        return False
