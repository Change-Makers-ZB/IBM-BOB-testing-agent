"""Dart language parser (Level 2)."""

from __future__ import annotations

import time
from typing import Any

from app.analysis.ast.parser_core.base_parser import LanguageParser
from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult, ParseStatus
from app.analysis.ast.parser_core.parser_diagnostic import DiagnosticSeverity, ParserDiagnostic
from app.config.settings import get_settings


class DartParser(LanguageParser):
    """Level-2 structural parser for Dart source code.

    Attempts to use tree-sitter-dart if installed; otherwise returns
    status PARSER_UNSUPPORTED cleanly without fabricating fake AST structures.
    """

    def __init__(self) -> None:
        self._grammar: Any | None = None
        self._ts_parser: Any | None = None

    @property
    def language(self) -> str:
        return "Dart"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".dart"})

    @property
    def parser_name(self) -> str:
        return "tree-sitter-dart"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("tree-sitter-dart")
        except Exception:
            return "0.0.0"

    @property
    def grammar_version(self) -> str:
        return self.parser_version

    @property
    def capabilities(self) -> ParserCapabilities:
        return ParserCapabilities(
            supports_functions=True,
            supports_classes=True,
            supports_interfaces=True,
            supports_imports=True,
            supports_comments=True,
            parser_level=2,
        )

    def parse(self, request: ParseRequest) -> ParseResult:
        t0 = time.perf_counter()
        engine_version = get_settings().ENGINE_VERSION

        # Attempt to load tree-sitter-dart grammar lazily
        if self._grammar is None:
            try:
                import tree_sitter_dart as tsdart
                from tree_sitter import Language, Parser
                self._grammar = Language(tsdart.language())
                self._ts_parser = Parser(self._grammar)
            except Exception:
                # Tree-sitter Dart grammar not installed
                return ParseResult(
                    status=ParseStatus.UNSUPPORTED,
                    language=self.language,
                    parser_name=self.parser_name,
                    parser_version=self.parser_version,
                    grammar_version=self.grammar_version,
                    engine_version=engine_version,
                    raw_tree=None,
                    diagnostics=[
                        ParserDiagnostic(
                            severity=DiagnosticSeverity.INFO,
                            message="tree-sitter-dart grammar is not available on this system.",
                            parser=self.parser_name,
                            parser_version=self.parser_version,
                        )
                    ],
                    parse_duration_ms=(time.perf_counter() - t0) * 1000,
                    source_bytes=request.source_bytes,
                )

        try:
            tree = self._ts_parser.parse(request.source_bytes)
            duration_ms = (time.perf_counter() - t0) * 1000
            has_error = tree.root_node.has_error
            status = ParseStatus.SUCCESS_WITH_ERRORS if has_error else ParseStatus.SUCCESS

            return ParseResult(
                status=status,
                language=self.language,
                parser_name=self.parser_name,
                parser_version=self.parser_version,
                grammar_version=self.grammar_version,
                engine_version=engine_version,
                raw_tree=tree,
                diagnostics=[],
                parse_duration_ms=duration_ms,
                source_bytes=request.source_bytes,
            )
        except Exception as exc:
            return ParseResult(
                status=ParseStatus.FAILED,
                language=self.language,
                parser_name=self.parser_name,
                parser_version=self.parser_version,
                grammar_version=self.grammar_version,
                engine_version=engine_version,
                raw_tree=None,
                error=str(exc),
                parse_duration_ms=(time.perf_counter() - t0) * 1000,
                source_bytes=request.source_bytes,
            )

    def validate(self, source: bytes) -> list[ParserDiagnostic]:
        req = ParseRequest(
            file_id="val",
            absolute_path="/tmp/test.dart",
            relative_path="test.dart",
            source_bytes=source,
            language=self.language,
        )
        res = self.parse(req)
        return res.diagnostics
