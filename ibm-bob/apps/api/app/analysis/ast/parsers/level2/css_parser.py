"""CSS language parser (Tree-sitter Level 2)."""

from __future__ import annotations

from typing import Any

from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parsers.treesitter.base_treesitter_parser import BaseTreeSitterParser


class CSSParser(BaseTreeSitterParser):
    """Level-2 parser for CSS source files using tree-sitter-css."""

    @property
    def language(self) -> str:
        return "CSS"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".css", ".scss", ".sass", ".less"})

    @property
    def parser_name(self) -> str:
        return "tree-sitter-css"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("tree-sitter-css")
        except Exception:
            return "unknown"

    @property
    def grammar_version(self) -> str:
        return self.parser_version

    @property
    def capabilities(self) -> ParserCapabilities:
        return ParserCapabilities(
            supports_comments=True,
            parser_level=2,
        )

    def _load_grammar(self) -> Any:
        import tree_sitter_css as tsc
        from tree_sitter import Language
        return Language(tsc.language())
