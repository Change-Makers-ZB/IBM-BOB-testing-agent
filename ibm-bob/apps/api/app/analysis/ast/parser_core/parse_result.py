"""
ParseResult — output from a language parser.

Contains the parse status, raw syntax tree (if available), diagnostics,
and timing metadata. The normalization engine transforms this into a
ProgramModel containing ASTNodes and ProgramEntities.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from app.analysis.ast.parser_core.parser_diagnostic import ParserDiagnostic


class ParseStatus(str, Enum):
    """Status of a parse operation.

    SUCCESS:              File parsed without syntax errors.
    SUCCESS_WITH_ERRORS:  File parsed but contains syntax error nodes
                          (tree-sitter error recovery produced a partial tree).
    FAILED:               Parser threw an exception or could not produce any tree.
    UNSUPPORTED:          No parser is registered for this language/extension.
    """

    SUCCESS = "success"
    SUCCESS_WITH_ERRORS = "success_with_errors"
    FAILED = "failed"
    UNSUPPORTED = "unsupported"


@dataclass
class ParseResult:
    """Output of LanguageParser.parse().

    Attributes:
        status: Overall parse outcome.
        language: Canonical language name.
        parser_name: Identifies the parser implementation.
        parser_version: Semantic version of the parser library.
        grammar_version: Version of the language grammar (may differ from parser).
        engine_version: IBM BOB engine version for reproducibility.
        raw_tree: The raw tree-sitter Tree object (or equivalent for non-TS parsers).
                  May be None if status is FAILED or UNSUPPORTED.
        diagnostics: List of parser diagnostics (errors, warnings, info).
        parse_duration_ms: Wall-clock time for the parse() call in milliseconds.
        normalization_duration_ms: Wall-clock time for normalization (filled in later).
        node_count: Total tree nodes (filled by normalizer).
        named_node_count: Named tree nodes (filled by normalizer).
        error_node_count: Number of ERROR/MISSING nodes.
        source_bytes: Reference to the original bytes (NOT stored in DB, used during normalization).
        error: Exception message if status is FAILED.
    """

    status: ParseStatus
    language: str
    parser_name: str
    parser_version: str
    grammar_version: str
    engine_version: str

    raw_tree: Any | None = None
    diagnostics: list[ParserDiagnostic] = field(default_factory=list)

    parse_duration_ms: float = 0.0
    normalization_duration_ms: float = 0.0

    node_count: int = 0
    named_node_count: int = 0
    error_node_count: int = 0

    source_bytes: bytes = field(default=b"", repr=False)
    error: str | None = None

    @property
    def has_errors(self) -> bool:
        """True if any diagnostics are at ERROR severity."""
        from app.analysis.ast.parser_core.parser_diagnostic import DiagnosticSeverity
        return any(d.severity == DiagnosticSeverity.ERROR for d in self.diagnostics)

    @property
    def is_usable(self) -> bool:
        """True if a tree exists and normalization can proceed."""
        return self.raw_tree is not None and self.status in (
            ParseStatus.SUCCESS,
            ParseStatus.SUCCESS_WITH_ERRORS,
        )
