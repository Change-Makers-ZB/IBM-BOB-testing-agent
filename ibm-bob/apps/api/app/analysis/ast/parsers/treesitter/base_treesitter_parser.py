"""
BaseTreeSitterParser — shared Tree-sitter implementation for all Level-1 parsers.

All language-specific parsers inherit this class and only need to:
1. Declare their language(), supported_extensions(), capabilities().
2. Provide a _load_grammar() implementation that returns the tree_sitter Language.

This base class handles:
- Tree-sitter parser instantiation and caching.
- Safe byte-based parsing (no string APIs).
- Iterative DFS traversal (not recursive — prevents stack overflow on deep ASTs).
- ERROR/MISSING node detection and diagnostic generation.
- ParseResult assembly with correct timing.
- Exception isolation — parse() never raises.
"""

from __future__ import annotations

import hashlib
import time
from abc import abstractmethod
from typing import Any

import structlog

from app.analysis.ast.parser_core.base_parser import LanguageParser
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult, ParseStatus
from app.analysis.ast.parser_core.parser_diagnostic import DiagnosticSeverity, ParserDiagnostic
from app.config.settings import get_settings

log = structlog.get_logger(__name__)

# IBM BOB engine version — stored in every ParseResult for reproducibility.
ENGINE_VERSION = "0.2.0"


class BaseTreeSitterParser(LanguageParser):
    """Shared Tree-sitter implementation base for all Level-1 language parsers.

    Subclasses must implement:
        language()
        supported_extensions()
        parser_name()
        parser_version()
        grammar_version()
        capabilities()
        _load_grammar()   → returns the tree_sitter Language object
    """

    def __init__(self) -> None:
        self._parser: Any | None = None           # tree_sitter.Parser, lazy-init
        self._grammar: Any | None = None          # tree_sitter Language, lazy-init
        self._load_error: str | None = None       # grammar load failure message

    # ─────────────────────────────────────────────────────────────────────
    # Abstract — must be provided by each language parser
    # ─────────────────────────────────────────────────────────────────────

    @abstractmethod
    def _load_grammar(self) -> Any:
        """Return the tree_sitter Language object for this language.

        Import the grammar package here (e.g., tree_sitter_python).
        Raise ImportError if the grammar package is not installed.
        """
        ...

    # ─────────────────────────────────────────────────────────────────────
    # Initialization (lazy, per-instance)
    # ─────────────────────────────────────────────────────────────────────

    def _ensure_parser(self) -> bool:
        """Initialize parser and grammar on first use.

        Returns True if ready, False if grammar could not be loaded.
        """
        if self._parser is not None:
            return True
        if self._load_error is not None:
            return False

        try:
            import tree_sitter
            grammar = self._load_grammar()
            parser = tree_sitter.Parser(grammar)
            self._grammar = grammar
            self._parser = parser
            return True
        except Exception as exc:
            self._load_error = str(exc)
            log.warning(
                "parser_grammar_load_failed",
                language=self.language,
                parser=self.parser_name,
                error=str(exc),
            )
            return False

    # ─────────────────────────────────────────────────────────────────────
    # parse() — main entry point
    # ─────────────────────────────────────────────────────────────────────

    def parse(self, request: ParseRequest) -> ParseResult:
        """Parse source bytes using Tree-sitter.

        Never raises. Returns UNSUPPORTED if grammar unavailable, FAILED on exception.
        """
        t_start = time.perf_counter()

        # Check grammar availability
        if not self._ensure_parser():
            return ParseResult(
                status=ParseStatus.UNSUPPORTED,
                language=self.language,
                parser_name=self.parser_name,
                parser_version=self.parser_version,
                grammar_version=self.grammar_version,
                engine_version=ENGINE_VERSION,
                error=f"Grammar not available: {self._load_error}",
                diagnostics=[
                    ParserDiagnostic(
                        severity=DiagnosticSeverity.WARNING,
                        message=f"Parser grammar for {self.language} is not installed.",
                        error_code="GRAMMAR_UNAVAILABLE",
                        parser=self.parser_name,
                        parser_version=self.parser_version,
                    )
                ],
            )

        # Size guard
        settings = get_settings()
        max_size = getattr(settings, "AST_MAX_FILE_SIZE_BYTES", 10_485_760)
        if len(request.source_bytes) > max_size:
            return ParseResult(
                status=ParseStatus.FAILED,
                language=self.language,
                parser_name=self.parser_name,
                parser_version=self.parser_version,
                grammar_version=self.grammar_version,
                engine_version=ENGINE_VERSION,
                error=f"File too large for AST parsing: {len(request.source_bytes)} bytes",
                diagnostics=[
                    ParserDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        message="File exceeds AST_MAX_FILE_SIZE_BYTES limit.",
                        error_code="FILE_TOO_LARGE",
                        parser=self.parser_name,
                        parser_version=self.parser_version,
                    )
                ],
            )

        try:
            tree = self._parser.parse(request.source_bytes)
            parse_duration_ms = (time.perf_counter() - t_start) * 1000

            diagnostics = self._extract_diagnostics(tree, request)
            error_count = sum(1 for d in diagnostics if d.severity == DiagnosticSeverity.ERROR)

            status = (
                ParseStatus.SUCCESS_WITH_ERRORS if error_count > 0 else ParseStatus.SUCCESS
            )

            log.info(
                "parse_completed",
                file_id=request.file_id,
                language=self.language,
                status=status.value,
                error_count=error_count,
                duration_ms=round(parse_duration_ms, 2),
            )

            return ParseResult(
                status=status,
                language=self.language,
                parser_name=self.parser_name,
                parser_version=self.parser_version,
                grammar_version=self.grammar_version,
                engine_version=ENGINE_VERSION,
                raw_tree=tree,
                diagnostics=diagnostics,
                parse_duration_ms=parse_duration_ms,
                error_node_count=error_count,
                source_bytes=request.source_bytes,
            )

        except Exception as exc:
            parse_duration_ms = (time.perf_counter() - t_start) * 1000
            log.error(
                "parse_failed",
                file_id=request.file_id,
                language=self.language,
                error=str(exc),
                exc_info=True,
            )
            return ParseResult(
                status=ParseStatus.FAILED,
                language=self.language,
                parser_name=self.parser_name,
                parser_version=self.parser_version,
                grammar_version=self.grammar_version,
                engine_version=ENGINE_VERSION,
                error=str(exc)[:1000],
                parse_duration_ms=parse_duration_ms,
                diagnostics=[
                    ParserDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        message=f"Parser exception: {exc!s}",
                        error_code="PARSER_EXCEPTION",
                        parser=self.parser_name,
                        parser_version=self.parser_version,
                    )
                ],
            )

    def validate(self, source: bytes) -> list[ParserDiagnostic]:
        """Quick validation — parse and return diagnostics only."""
        from app.analysis.ast.parser_core.parse_request import ParseRequest as PR
        req = PR(
            file_id="__validate__",
            absolute_path="",
            relative_path="",
            source_bytes=source,
            language=self.language,
        )
        result = self.parse(req)
        return result.diagnostics

    # ─────────────────────────────────────────────────────────────────────
    # Diagnostic extraction — iterative tree walk
    # ─────────────────────────────────────────────────────────────────────

    def _extract_diagnostics(
        self, tree: Any, request: ParseRequest
    ) -> list[ParserDiagnostic]:
        """Walk the tree iteratively and collect ERROR/MISSING nodes as diagnostics."""
        diagnostics: list[ParserDiagnostic] = []
        stack = [tree.root_node]

        while stack:
            node = stack.pop()

            if node.type == "ERROR":
                diagnostics.append(
                    ParserDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        message=(
                            f"Syntax error in {self.language} source at "
                            f"line {node.start_point[0] + 1}, column {node.start_point[1]}"
                        ),
                        node_type="ERROR",
                        start_line=node.start_point[0],
                        start_column=node.start_point[1],
                        end_line=node.end_point[0],
                        end_column=node.end_point[1],
                        start_byte=node.start_byte,
                        end_byte=node.end_byte,
                        error_code="SYNTAX_ERROR",
                        parser=self.parser_name,
                        parser_version=self.parser_version,
                    )
                )
            elif node.is_missing:
                diagnostics.append(
                    ParserDiagnostic(
                        severity=DiagnosticSeverity.ERROR,
                        message=(
                            f"Missing {node.type!r} in {self.language} source at "
                            f"line {node.start_point[0] + 1}, column {node.start_point[1]}"
                        ),
                        node_type=f"MISSING:{node.type}",
                        start_line=node.start_point[0],
                        start_column=node.start_point[1],
                        end_line=node.end_point[0],
                        end_column=node.end_point[1],
                        start_byte=node.start_byte,
                        end_byte=node.end_byte,
                        error_code="MISSING_NODE",
                        parser=self.parser_name,
                        parser_version=self.parser_version,
                    )
                )

            # Push children (reversed so left-to-right ordering when popped)
            stack.extend(reversed(node.children))

        return diagnostics
