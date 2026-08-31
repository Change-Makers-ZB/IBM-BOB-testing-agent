"""
ParserDiagnostic — a single diagnostic (error/warning/info) from a parser.

Diagnostics are separate from Python exceptions. A file can be parsed
successfully but still contain syntax errors, which are reported as diagnostics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class DiagnosticSeverity(str, Enum):
    """Severity levels for parser diagnostics."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class ParserDiagnostic:
    """A single diagnostic produced during parsing or normalization.

    Attributes:
        severity: INFO, WARNING, or ERROR.
        message: Human-readable description.
        node_type: Tree-sitter node type where the error occurs (e.g., "ERROR", "MISSING").
        start_line: 0-indexed line number (converted to 1-indexed in persistence layer).
        start_column: 0-indexed column.
        end_line: 0-indexed end line.
        end_column: 0-indexed end column.
        start_byte: Byte offset of error start.
        end_byte: Byte offset of error end.
        error_code: Optional machine-readable code (e.g., "SYNTAX_ERROR", "MISSING_NODE").
        parser: Name of the parser that produced this diagnostic.
        parser_version: Version of the parser.
    """

    severity: DiagnosticSeverity
    message: str
    node_type: str | None = None
    start_line: int = 0
    start_column: int = 0
    end_line: int = 0
    end_column: int = 0
    start_byte: int = 0
    end_byte: int = 0
    error_code: str | None = None
    parser: str = ""
    parser_version: str = ""

    def to_dict(self) -> dict:
        """Serialize to a plain dictionary."""
        return {
            "severity": self.severity.value,
            "message": self.message,
            "node_type": self.node_type,
            "start_line": self.start_line,
            "start_column": self.start_column,
            "end_line": self.end_line,
            "end_column": self.end_column,
            "start_byte": self.start_byte,
            "end_byte": self.end_byte,
            "error_code": self.error_code,
            "parser": self.parser,
            "parser_version": self.parser_version,
        }
