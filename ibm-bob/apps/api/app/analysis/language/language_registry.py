"""
LanguageRegistry — central registry for all supported languages.

Uses a registry pattern so new languages can be added by registering
a LanguageDefinition without modifying detection logic.
"""

from __future__ import annotations

from app.analysis.language.language_definition import LanguageDefinition


class LanguageRegistry:
    """Registry that maps extensions and filenames to LanguageDefinitions.

    Languages self-register by calling registry.register(definition).
    The registry is queried by the LanguageDetector during file scanning.
    """

    def __init__(self) -> None:
        self._by_name: dict[str, LanguageDefinition] = {}
        self._by_extension: dict[str, list[LanguageDefinition]] = {}
        self._by_filename: dict[str, LanguageDefinition] = {}

    def register(self, definition: LanguageDefinition) -> None:
        """Register a language definition.

        Args:
            definition: The language to register.

        Raises:
            ValueError: If a language with the same name is already registered.
        """
        name_lower = definition.name.lower()
        if name_lower in self._by_name:
            raise ValueError(f"Language already registered: {definition.name!r}")

        self._by_name[name_lower] = definition

        for ext in definition.extensions:
            self._by_extension.setdefault(ext.lower(), []).append(definition)

        for fname in definition.filenames:
            # Last-registered wins for exact filename matches at same priority
            existing = self._by_filename.get(fname.lower())
            if existing is None or definition.priority >= existing.priority:
                self._by_filename[fname.lower()] = definition

    def get_by_name(self, name: str) -> LanguageDefinition | None:
        """Return a language by its canonical name (case-insensitive)."""
        return self._by_name.get(name.lower())

    def get_by_extension(self, extension: str) -> LanguageDefinition | None:
        """Return the highest-priority language for a given extension."""
        candidates = self._by_extension.get(extension.lower(), [])
        if not candidates:
            return None
        return max(candidates, key=lambda d: d.priority)

    def get_by_filename(self, filename: str) -> LanguageDefinition | None:
        """Return a language definition for an exact filename match."""
        return self._by_filename.get(filename.lower())

    def all_languages(self) -> list[LanguageDefinition]:
        """Return all registered language definitions."""
        return list(self._by_name.values())

    def __len__(self) -> int:
        return len(self._by_name)

    def __repr__(self) -> str:
        return f"<LanguageRegistry languages={list(self._by_name.keys())}>"
