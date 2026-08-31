"""C# language parser (Tree-sitter Level 1)."""

from __future__ import annotations

from typing import Any

from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parsers.treesitter.base_treesitter_parser import BaseTreeSitterParser


class CSharpParser(BaseTreeSitterParser):
    """Level-1 parser for C# source files using tree-sitter-c-sharp."""

    @property
    def language(self) -> str:
        return "C#"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".cs", ".csx"})

    @property
    def parser_name(self) -> str:
        return "tree-sitter-c-sharp"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("tree-sitter-c-sharp")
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
            supports_structs=True,
            supports_methods=True,
            supports_constructors=True,
            supports_parameters=True,
            supports_variables=True,
            supports_constants=True,
            supports_fields=True,
            supports_properties=True,
            supports_imports=True,
            supports_namespaces=True,
            supports_types=True,
            supports_generics=True,
            supports_generics_bounds=True,
            supports_enums=True,
            supports_type_aliases=True,
            supports_annotations=True,
            supports_comments=True,
            supports_docstrings=True,
            supports_async=True,
            supports_exceptions=True,
            supports_visibility=True,
            parser_level=1,
        )

    def _load_grammar(self) -> Any:
        import tree_sitter_c_sharp as tsc
        from tree_sitter import Language
        return Language(tsc.language())
