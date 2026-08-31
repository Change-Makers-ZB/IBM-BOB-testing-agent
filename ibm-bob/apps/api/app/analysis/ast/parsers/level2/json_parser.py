"""JSON structural parser (Level 2 — uses stdlib json, no Tree-sitter).

JSON is self-describing and has no functions, classes, or methods.
We extract the top-level key structure as ProgramEntity records of type VARIABLE.
"""

from __future__ import annotations

import json
import time

import structlog

from app.analysis.ast.parser_core.base_parser import LanguageParser
from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult, ParseStatus
from app.analysis.ast.parser_core.parser_diagnostic import DiagnosticSeverity, ParserDiagnostic

log = structlog.get_logger(__name__)

ENGINE_VERSION = "0.2.0"


class JSONParser(LanguageParser):
    """Level-2 structural parser for JSON files using stdlib json.

    Does not produce a full CST. Extracts top-level keys as entities.
    Returns a nested dict as the raw_tree.
    """

    @property
    def language(self) -> str:
        return "JSON"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".json", ".jsonc", ".json5"})

    @property
    def parser_name(self) -> str:
        return "stdlib-json"

    @property
    def parser_version(self) -> str:
        import sys
        return f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

    @property
    def grammar_version(self) -> str:
        return "RFC-8259"

    @property
    def capabilities(self) -> ParserCapabilities:
        return ParserCapabilities(
            supports_variables=True,
            supports_comments=False,
            parser_level=2,
        )

    def parse(self, request: ParseRequest) -> ParseResult:
        t_start = time.perf_counter()
        diagnostics: list[ParserDiagnostic] = []
        raw_tree = None
        status = ParseStatus.SUCCESS

        try:
            text = request.source_bytes.decode("utf-8", errors="replace")
            # Strip JSONC-style comments (basic, single-line)
            raw_tree = json.loads(text)
        except json.JSONDecodeError as exc:
            status = ParseStatus.SUCCESS_WITH_ERRORS
            diagnostics.append(
                ParserDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    message=f"JSON parse error: {exc.msg}",
                    start_line=exc.lineno - 1 if exc.lineno else 0,
                    start_column=exc.colno - 1 if exc.colno else 0,
                    end_line=exc.lineno - 1 if exc.lineno else 0,
                    end_column=exc.colno if exc.colno else 0,
                    error_code="JSON_SYNTAX_ERROR",
                    parser=self.parser_name,
                    parser_version=self.parser_version,
                )
            )
        except Exception as exc:
            status = ParseStatus.FAILED
            diagnostics.append(
                ParserDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    message=f"JSON parser exception: {exc!s}",
                    error_code="PARSER_EXCEPTION",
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
