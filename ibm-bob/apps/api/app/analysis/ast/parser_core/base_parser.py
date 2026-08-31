"""
LanguageParser — abstract base class for all language parsers.

All concrete parsers (Tree-sitter, stdlib JSON, sqlglot SQL, etc.) must
implement this interface. The application interacts only with this abstraction,
never with parser internals directly.

Architecture:
    ParserRegistry
          ↓
    LanguageParser  (this ABC)
          ↓
    TreeSitterLanguageParser  (concrete base for TS parsers)
          ↓
    PythonParser, JavaScriptParser, ...

Future alternatives:
    RoslynParser (C# via Roslyn API)
    ClangParser (C/C++ via libclang)
    LSPParser (generic LSP-based)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.analysis.ast.parser_core.capabilities import ParserCapabilities
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseResult
from app.analysis.ast.parser_core.parser_diagnostic import ParserDiagnostic


class LanguageParser(ABC):
    """Abstract base class for all IBM BOB language parsers.

    Every implementation must be:
    - Deterministic: same input → same output for same parser version
    - Error-tolerant: never raise an unhandled exception from parse()
    - Safe: never execute source code
    - Stateless: safe to reuse across multiple parse() calls
    """

    # ─────────────────────────────────────────────────────────────────────
    # Identity properties (must be overridden by concrete parsers)
    # ─────────────────────────────────────────────────────────────────────

    @property
    @abstractmethod
    def language(self) -> str:
        """Canonical language name (e.g., 'Python', 'TypeScript')."""
        ...

    @property
    @abstractmethod
    def supported_extensions(self) -> frozenset[str]:
        """File extensions this parser handles (e.g., frozenset({'.py', '.pyw'}))."""
        ...

    @property
    @abstractmethod
    def parser_name(self) -> str:
        """Human-readable parser implementation name (e.g., 'tree-sitter-python')."""
        ...

    @property
    @abstractmethod
    def parser_version(self) -> str:
        """Semantic version of the parser library."""
        ...

    @property
    @abstractmethod
    def grammar_version(self) -> str:
        """Version of the language grammar (may differ from the parser library version)."""
        ...

    @property
    @abstractmethod
    def capabilities(self) -> ParserCapabilities:
        """Structural capabilities exposed by this parser."""
        ...

    # ─────────────────────────────────────────────────────────────────────
    # Core operations
    # ─────────────────────────────────────────────────────────────────────

    @abstractmethod
    def parse(self, request: ParseRequest) -> ParseResult:
        """Parse source code and return a ParseResult.

        Contract:
        - MUST NOT raise an exception — catch internally and return FAILED status.
        - MUST NOT execute the source code.
        - MUST return a ParseResult with status=UNSUPPORTED if this parser cannot
          handle the given language/extension.
        - MUST populate diagnostics with ERROR-level entries for syntax errors.
        - MUST be deterministic for the same (source_bytes, parser_version).

        Args:
            request: ParseRequest containing source bytes and metadata.

        Returns:
            ParseResult with status, tree (if available), and diagnostics.
        """
        ...

    @abstractmethod
    def validate(self, source: bytes) -> list[ParserDiagnostic]:
        """Validate source bytes without full normalization.

        Useful for quick syntax checks. Returns diagnostics only.
        Does not produce an AST tree or normalized entities.
        """
        ...

    # ─────────────────────────────────────────────────────────────────────
    # Optional hooks (may be overridden)
    # ─────────────────────────────────────────────────────────────────────

    def is_supported_file(self, extension: str, filename: str = "") -> bool:
        """Return True if this parser can handle a file with the given extension/name."""
        return extension.lower() in self.supported_extensions

    def __repr__(self) -> str:
        return (
            f"<{self.__class__.__name__} "
            f"language={self.language!r} "
            f"version={self.parser_version!r}>"
        )
