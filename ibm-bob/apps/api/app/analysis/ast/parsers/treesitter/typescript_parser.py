"""TypeScript language parser (Tree-sitter Level 1).

tree-sitter-typescript exposes two grammars:
  - language_typescript()  → for .ts and .cts/.mts files
  - language_tsx()         → for .tsx files (JSX embedded in TypeScript)
"""

from __future__ import annotations

from typing import Any

from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult, ParseStatus
from app.analysis.ast.parser_core.parser_diagnostic import DiagnosticSeverity, ParserDiagnostic
from app.analysis.ast.parsers.treesitter.base_treesitter_parser import BaseTreeSitterParser, ENGINE_VERSION


class TypeScriptParser(BaseTreeSitterParser):
    """Level-1 parser for TypeScript source files (including TSX).

    Selects between language_typescript and language_tsx based on extension.
    """

    def __init__(self) -> None:
        super().__init__()
        self._tsx_parser: Any | None = None
        self._tsx_grammar: Any | None = None
        self._tsx_load_error: str | None = None

    @property
    def language(self) -> str:
        return "TypeScript"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".ts", ".tsx", ".mts", ".cts"})

    @property
    def parser_name(self) -> str:
        return "tree-sitter-typescript"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("tree-sitter-typescript")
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
            supports_exports=True,
            supports_modules=True,
            supports_namespaces=True,
            supports_types=True,
            supports_generics=True,
            supports_generics_bounds=True,
            supports_enums=True,
            supports_type_aliases=True,
            supports_decorators=True,
            supports_comments=True,
            supports_docstrings=True,
            supports_async=True,
            supports_generators=True,
            supports_exceptions=True,
            supports_visibility=True,
            parser_level=1,
        )

    def _load_grammar(self) -> Any:
        import tree_sitter_typescript as tst
        from tree_sitter import Language
        return Language(tst.language_typescript())

    def _ensure_tsx_parser(self) -> bool:
        """Initialize the TSX parser (for .tsx files)."""
        if self._tsx_parser is not None:
            return True
        if self._tsx_load_error is not None:
            return False
        try:
            import tree_sitter_typescript as tst
            from tree_sitter import Language
            grammar = Language(tst.language_tsx())
            import tree_sitter
            self._tsx_grammar = grammar
            self._tsx_parser = tree_sitter.Parser(grammar)
            return True
        except Exception as exc:
            self._tsx_load_error = str(exc)
            return False

    def parse(self, request: ParseRequest) -> ParseResult:
        """Override to select TSX grammar for .tsx files."""
        ext = request.relative_path.rsplit(".", 1)[-1].lower() if "." in request.relative_path else ""
        if ext == "tsx":
            if not self._ensure_tsx_parser():
                # Fall back to TS parser
                return super().parse(request)
            # Temporarily swap parsers for TSX parsing
            original_parser = self._parser
            original_grammar = self._grammar
            self._parser = self._tsx_parser
            self._grammar = self._tsx_grammar
            result = super().parse(request)
            self._parser = original_parser
            self._grammar = original_grammar
            return result
        return super().parse(request)
