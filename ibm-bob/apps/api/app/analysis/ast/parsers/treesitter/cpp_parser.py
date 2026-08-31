"""C++ language parser (Tree-sitter Level 1)."""

from __future__ import annotations

from typing import Any

from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parsers.treesitter.base_treesitter_parser import BaseTreeSitterParser


class CppParser(BaseTreeSitterParser):
    """Level-1 parser for C and C++ source files using tree-sitter-cpp.

    tree-sitter-cpp handles both C and C++ syntax.
    .c files are parsed with the C++ grammar (which is a strict superset).
    """

    @property
    def language(self) -> str:
        return "C++"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".cpp", ".cc", ".cxx", ".c", ".h", ".hpp", ".hxx", ".cu"})

    @property
    def parser_name(self) -> str:
        return "tree-sitter-cpp"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("tree-sitter-cpp")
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
            supports_structs=True,
            supports_methods=True,
            supports_constructors=True,
            supports_parameters=True,
            supports_variables=True,
            supports_constants=True,
            supports_fields=True,
            supports_namespaces=True,
            supports_types=True,
            supports_generics=True,
            supports_type_aliases=True,
            supports_comments=True,
            supports_templates=True,
            supports_visibility=True,
            parser_level=1,
        )

    def _load_grammar(self) -> Any:
        import tree_sitter_cpp as tscpp
        from tree_sitter import Language
        return Language(tscpp.language())
