"""Java language parser (Tree-sitter Level 1)."""

from __future__ import annotations

from typing import Any

from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parsers.treesitter.base_treesitter_parser import BaseTreeSitterParser


class JavaParser(BaseTreeSitterParser):
    """Level-1 parser for Java source files using tree-sitter-java."""

    @property
    def language(self) -> str:
        return "Java"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".java"})

    @property
    def parser_name(self) -> str:
        return "tree-sitter-java"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("tree-sitter-java")
        except Exception:
            return "unknown"

    @property
    def grammar_version(self) -> str:
        return self.parser_version

    @property
    def capabilities(self) -> ParserCapabilities:
        return ParserCapabilities(
            supports_functions=True,
            supports_classes=True,
            supports_interfaces=True,
            supports_methods=True,
            supports_constructors=True,
            supports_parameters=True,
            supports_variables=True,
            supports_constants=True,
            supports_fields=True,
            supports_imports=True,
            supports_namespaces=True,
            supports_packages=True,
            supports_types=True,
            supports_generics=True,
            supports_generics_bounds=True,
            supports_enums=True,
            supports_annotations=True,
            supports_comments=True,
            supports_docstrings=True,
            supports_exceptions=True,
            supports_visibility=True,
            parser_level=1,
        )

    def _load_grammar(self) -> Any:
        import tree_sitter_java as tsj
        from tree_sitter import Language
        return Language(tsj.language())
