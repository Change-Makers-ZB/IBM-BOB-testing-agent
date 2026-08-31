"""Markdown parser (Level 3 — heading/doc extraction only).

Extracts heading hierarchy as documentation entities. No AST tree.
"""

from __future__ import annotations

import re
import time

from app.analysis.ast.parser_core.base_parser import LanguageParser
from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult, ParseStatus
from app.analysis.ast.parser_core.parser_diagnostic import ParserDiagnostic

ENGINE_VERSION = "0.2.0"

# ATX heading pattern: # through ######
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)(?:\s+#+)?\s*$", re.MULTILINE)


class MarkdownParser(LanguageParser):
    """Level-3 documentation parser for Markdown files.

    Extracts headings and their positions. Does not produce a full AST.
    The raw_tree is a list of (level, text, line) tuples.
    """

    @property
    def language(self) -> str:
        return "Markdown"

    @property
    def supported_extensions(self) -> frozenset[str]:
        return frozenset({".md", ".mdx", ".markdown"})

    @property
    def parser_name(self) -> str:
        return "regex-markdown"

    @property
    def parser_version(self) -> str:
        return "0.2.0"

    @property
    def grammar_version(self) -> str:
        return "CommonMark-1.0"

    @property
    def capabilities(self) -> ParserCapabilities:
        return ParserCapabilities(
            supports_comments=False,
            supports_docstrings=True,
            parser_level=3,
        )

    def parse(self, request: ParseRequest) -> ParseResult:
        t_start = time.perf_counter()
        try:
            text = request.source_bytes.decode("utf-8", errors="replace")
            headings = []
            for match in _HEADING_RE.finditer(text):
                level = len(match.group(1))
                heading_text = match.group(2).strip()
                line_num = text[: match.start()].count("\n")
                headings.append({"level": level, "text": heading_text, "line": line_num})
            raw_tree = headings
            status = ParseStatus.SUCCESS
        except Exception:
            raw_tree = []
            status = ParseStatus.FAILED

        parse_duration_ms = (time.perf_counter() - t_start) * 1000
        return ParseResult(
            status=status,
            language=self.language,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            grammar_version=self.grammar_version,
            engine_version=ENGINE_VERSION,
            raw_tree=raw_tree,
            diagnostics=[],
            parse_duration_ms=parse_duration_ms,
            source_bytes=request.source_bytes,
        )

    def validate(self, source: bytes) -> list[ParserDiagnostic]:
        return []
