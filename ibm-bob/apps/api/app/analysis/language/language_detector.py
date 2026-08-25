"""
LanguageDetector — detects programming language from file path.

Uses the LanguageRegistry to perform deterministic detection.
Does NOT execute any file content (safe for untrusted repositories).
"""

from __future__ import annotations

from pathlib import Path

from app.analysis.language.language_definition import LanguageDefinition
from app.analysis.language.language_registry import LanguageRegistry
from app.analysis.language.languages import create_default_registry


class LanguageDetector:
    """Detects the programming language of a file from its path metadata.

    Detection order (highest to lowest priority):
    1. Exact filename match (e.g., "Makefile", "Dockerfile")
    2. File extension match (highest priority language wins)
    3. No match → returns None

    Note: This is a structural analysis tool only. File contents are never
    read or executed during language detection.
    """

    def __init__(self, registry: LanguageRegistry | None = None) -> None:
        self._registry = registry or create_default_registry()

    def detect(self, path: Path) -> LanguageDefinition | None:
        """Detect the language for a given file path.

        Args:
            path: Path to the file (only the name and extension are used).

        Returns:
            A LanguageDefinition if a match is found, else None.
        """
        filename = path.name
        extension = path.suffix

        # 1. Exact filename match (highest specificity)
        match = self._registry.get_by_filename(filename)
        if match:
            return match

        # 2. Extension match
        if extension:
            match = self._registry.get_by_extension(extension)
            if match:
                return match

        return None

    def detect_name(self, path: Path) -> str | None:
        """Return just the language name string, or None if undetected."""
        result = self.detect(path)
        return result.name if result else None

    @property
    def registry(self) -> LanguageRegistry:
        return self._registry
