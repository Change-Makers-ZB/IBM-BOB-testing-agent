"""SQL structural parser (Level 2 — uses sqlglot).

Extracts SQL statements and referenced tables/views.
"""

from __future__ import annotations

import time

import structlog

from app.analysis.ast.parser_core.base_parser import LanguageParser
from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult, ParseStatus
from app.analysis.ast.parser_core.parser_diagnostic import DiagnosticSeverity, ParserDiagnostic

log = structlog.get_logger(__name__)
ENGINE_VERSION = "0.2.0"


class SQLParser(LanguageParser):
    """Level-2 structural parser for SQL files using sqlglot."""

    @property
    def language(self) -> str:
        return "SQL"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".sql"})

    @property
    def parser_name(self) -> str:
        return "sqlglot"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("sqlglot")
        except Exception:
            return "unknown"

    @property
    def grammar_version(self) -> str:
        return "ANSI-SQL"

    @property
    def capabilities(self) -> ParserCapabilities:
        return ParserCapabilities(
            supports_functions=True,
            supports_variables=True,
            supports_comments=True,
            parser_level=2,
        )

    def parse(self, request: ParseRequest) -> ParseResult:
        t_start = time.perf_counter()
        diagnostics: list[ParserDiagnostic] = []
        raw_tree = None
        status = ParseStatus.SUCCESS

        try:
            import sqlglot
            text = request.source_bytes.decode("utf-8", errors="replace")
            # sqlglot.parse returns a list of AST nodes, one per statement.
            # errors="warn" means parse errors are collected, not raised.
            statements = sqlglot.parse(text, error_level=sqlglot.ErrorLevel.WARN)
            raw_tree = statements  # list of sqlglot expression trees

            # Collect parse errors from sqlglot
            parse_errors = sqlglot.parse(text, error_level=sqlglot.ErrorLevel.IMMEDIATE)

        except Exception as exc:
            # This catches IMMEDIATE-level parse errors
            err_msg = str(exc)[:500]
            status = ParseStatus.SUCCESS_WITH_ERRORS
            diagnostics.append(
                ParserDiagnostic(
                    severity=DiagnosticSeverity.WARNING,
                    message=f"SQL parse warning: {err_msg}",
                    error_code="SQL_PARSE_WARNING",
                    parser=self.parser_name,
                    parser_version=self.parser_version,
                )
            )

        parse_duration_ms = (time.perf_counter() - t_start) * 1000
        return ParseResult(
            status=status,
            language=self.language,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            grammar_version=self.grammar_version,
            engine_version=ENGINE_VERSION,
            raw_tree=raw_tree,
            diagnostics=diagnostics,
            parse_duration_ms=parse_duration_ms,
            source_bytes=request.source_bytes,
        )

    def validate(self, source: bytes) -> list[ParserDiagnostic]:
        req = ParseRequest(
            file_id="__validate__",
            absolute_path="",
            relative_path="",
            source_bytes=source,
            language=self.language,
        )
        return self.parse(req).diagnostics
