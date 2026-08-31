"""YAML structural parser (Level 2 — uses PyYAML).

Extracts the structural key hierarchy as entity records.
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


class YAMLParser(LanguageParser):
    """Level-2 structural parser for YAML files using PyYAML."""

    @property
    def language(self) -> str:
        return "YAML"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".yaml", ".yml"})

    @property
    def parser_name(self) -> str:
        return "pyyaml"

    @property
    def parser_version(self) -> str:
        try:
            from importlib.metadata import version
            return version("pyyaml")
        except Exception:
            return "unknown"

    @property
    def grammar_version(self) -> str:
        return "YAML-1.1"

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
            import yaml
            text = request.source_bytes.decode("utf-8", errors="replace")
            raw_tree = yaml.safe_load(text)
        except Exception as exc:
            status = ParseStatus.SUCCESS_WITH_ERRORS
            line = getattr(exc, "problem_mark", None)
            start_line = (line.line if line else 0)
            diagnostics.append(
                ParserDiagnostic(
                    severity=DiagnosticSeverity.ERROR,
                    message=f"YAML parse error: {exc!s}",
                    start_line=start_line,
                    error_code="YAML_SYNTAX_ERROR",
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
