"""
ParserRegistry — central registry mapping language names to LanguageParser instances.

Mirrors the LanguageRegistry pattern already established in Phase 1.
Parsers self-register at startup; analysis code queries the registry
rather than instantiating parsers directly.

Usage:
    registry = ParserRegistry()
    registry.register(PythonParser())
    parser = registry.get("Python")
    result = parser.parse(request)
"""

from __future__ import annotations

import structlog

from app.analysis.ast.parser_core.base_parser import LanguageParser

log = structlog.get_logger(__name__)


class ParserRegistry:
    """Registry that maps language names to LanguageParser implementations.

    Design principles:
    - No giant if/else blocks — pure registry lookup.
    - Thread-safe reads (Python GIL covers dict reads).
    - Duplicate registration raises ValueError (fail fast).
    - Missing language returns None (caller decides how to handle).
    """

    def __init__(self) -> None:
        self._by_language: dict[str, LanguageParser] = {}
        self._by_extension: dict[str, LanguageParser] = {}

    def register(self, parser: LanguageParser) -> None:
        """Register a parser.

        Args:
            parser: A concrete LanguageParser instance.

        Raises:
            ValueError: If a parser for this language is already registered.
        """
        lang_key = parser.language.lower()
        if lang_key in self._by_language:
            raise ValueError(
                f"Parser already registered for language: {parser.language!r}"
            )
        self._by_language[lang_key] = parser

        for ext in parser.supported_extensions:
            # If two parsers claim the same extension, last registration wins.
            # (TypeScript takes priority over JavaScript for .tsx — handled by
            #  registration order in registry_setup.py)
            self._by_extension[ext.lower()] = parser

        log.debug(
            "parser_registered",
            language=parser.language,
            parser=parser.parser_name,
            version=parser.parser_version,
            extensions=list(parser.supported_extensions),
        )

    def get(self, language: str) -> LanguageParser | None:
        """Return the parser for a given language name (case-insensitive).

        Returns None if no parser is registered.
        """
        return self._by_language.get(language.lower())

    def get_by_extension(self, extension: str) -> LanguageParser | None:
        """Return the parser for a given file extension (e.g., '.py').

        Returns None if no parser is registered for the extension.
        """
        return self._by_extension.get(extension.lower())

    def supports(self, language: str) -> bool:
        """Return True if a parser is registered for this language."""
        return language.lower() in self._by_language

    def list_supported_languages(self) -> list[str]:
        """Return canonical names of all registered languages (sorted)."""
        return sorted(p.language for p in self._by_language.values())

    def all_parsers(self) -> list[LanguageParser]:
        """Return all registered parsers."""
        return list(self._by_language.values())

    def __len__(self) -> int:
        return len(self._by_language)

    def __repr__(self) -> str:
        langs = self.list_supported_languages()
        return f"<ParserRegistry languages={langs}>"
