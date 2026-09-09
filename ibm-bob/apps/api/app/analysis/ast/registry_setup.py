"""
Parser registry bootstrap.

Creates and populates the singleton ParserRegistry with all built-in parsers.
Called once at application startup (or lazily on first access).

Design mirrors app/analysis/language/languages.py (Phase 1 pattern).
"""

from __future__ import annotations

from functools import lru_cache

import structlog

from app.analysis.ast.parser_core.parser_registry import ParserRegistry

log = structlog.get_logger(__name__)


def _create_parser_registry() -> ParserRegistry:
    """Instantiate all parsers and register them."""
    registry = ParserRegistry()

    # ─────────────────────────────────────────────────────────────────────
    # Level 1 — Full structural parsers (Tree-sitter)
    # Registration order matters for extensions claimed by multiple parsers.
    # TypeScript is registered before JavaScript so .tsx/.ts are not claimed by JS.
    # ─────────────────────────────────────────────────────────────────────

    from app.analysis.ast.parsers.treesitter.cpp_parser import CppParser
    from app.analysis.ast.parsers.treesitter.csharp_parser import CSharpParser
    from app.analysis.ast.parsers.treesitter.go_parser import GoParser
    from app.analysis.ast.parsers.treesitter.java_parser import JavaParser
    from app.analysis.ast.parsers.treesitter.javascript_parser import JavaScriptParser
    from app.analysis.ast.parsers.treesitter.python_parser import PythonParser
    from app.analysis.ast.parsers.treesitter.typescript_parser import TypeScriptParser

    _level1_parsers = [
        PythonParser(),
        TypeScriptParser(),     # Must be before JavaScript
        JavaScriptParser(),
        JavaParser(),
        CSharpParser(),
        GoParser(),
        CppParser(),
    ]

    for parser in _level1_parsers:
        try:
            registry.register(parser)
            log.debug(
                "parser_registered_level1",
                language=parser.language,
                parser=parser.parser_name,
                version=parser.parser_version,
            )
        except Exception as exc:
            log.warning(
                "parser_registration_failed",
                language=parser.language,
                error=str(exc),
            )

    # ─────────────────────────────────────────────────────────────────────
    # Level 2 — Structural parsers (Tree-sitter or stdlib)
    # ─────────────────────────────────────────────────────────────────────

    from app.analysis.ast.parsers.level2.css_parser import CSSParser
    from app.analysis.ast.parsers.level2.dart_parser import DartParser
    from app.analysis.ast.parsers.level2.html_parser import HTMLParser
    from app.analysis.ast.parsers.level2.json_parser import JSONParser
    from app.analysis.ast.parsers.level2.sql_parser import SQLParser
    from app.analysis.ast.parsers.level2.yaml_parser import YAMLParser

    _level2_parsers = [
        HTMLParser(),
        CSSParser(),
        JSONParser(),
        YAMLParser(),
        SQLParser(),
        DartParser(),
    ]

    for parser in _level2_parsers:
        try:
            registry.register(parser)
            log.debug(
                "parser_registered_level2",
                language=parser.language,
                parser=parser.parser_name,
            )
        except Exception as exc:
            log.warning(
                "parser_registration_failed",
                language=parser.language,
                error=str(exc),
            )

    # ─────────────────────────────────────────────────────────────────────
    # Level 3 — Documentation parsers
    # ─────────────────────────────────────────────────────────────────────

    from app.analysis.ast.parsers.level2.markdown_parser import MarkdownParser

    _level3_parsers = [
        MarkdownParser(),
    ]

    for parser in _level3_parsers:
        try:
            registry.register(parser)
            log.debug(
                "parser_registered_level3",
                language=parser.language,
                parser=parser.parser_name,
            )
        except Exception as exc:
            log.warning(
                "parser_registration_failed",
                language=parser.language,
                error=str(exc),
            )

    log.info(
        "parser_registry_initialized",
        total_parsers=len(registry),
        languages=registry.list_supported_languages(),
    )

    return registry


@lru_cache(maxsize=1)
def get_parser_registry() -> ParserRegistry:
    """Return the singleton ParserRegistry (created on first call, cached thereafter).

    Follows the same pattern as app/config/settings.py get_settings().
    """
    return _create_parser_registry()
