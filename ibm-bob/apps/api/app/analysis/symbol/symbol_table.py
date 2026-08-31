"""SymbolTable — scope-aware symbol table data structure."""

from __future__ import annotations

import hashlib
import uuid
from typing import Any


def det_symbol_id(scan_id: str, file_id: str, qualified_name: str, symbol_kind: str, start_line: int = 0, start_col: int = 0) -> str:
    """Generate a deterministic UUID string for a symbol."""
    raw = f"{scan_id}:{file_id}:{qualified_name}:{symbol_kind}:{start_line}:{start_col}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


class SymbolTable:
    """Scope-aware symbol table supporting lexical scope hierarchy."""

    def __init__(self, scope_id: str, scope_type: str, parent: SymbolTable | None = None) -> None:
        self.scope_id = scope_id
        self.scope_type = scope_type
        self.parent = parent
        self.symbols: dict[str, dict[str, Any]] = {}
        self.children: list[SymbolTable] = []

        if parent:
            parent.children.append(self)

    def define(self, name: str, symbol_data: dict[str, Any]) -> None:
        """Define a symbol in the current local scope."""
        self.symbols[name] = symbol_data

    def lookup_local(self, name: str) -> dict[str, Any] | None:
        """Look up a symbol in the current scope only."""
        return self.symbols.get(name)

    def lookup(self, name: str) -> tuple[dict[str, Any] | None, SymbolTable | None]:
        """Look up a symbol walking up the parent scope chain.

        Returns (symbol_data, defining_scope).
        """
        curr: SymbolTable | None = self
        while curr is not None:
            if name in curr.symbols:
                return curr.symbols[name], curr
            curr = curr.parent
        return None, None

    def lookup_global(self) -> SymbolTable:
        """Find the root global scope."""
        curr = self
        while curr.parent is not None:
            curr = curr.parent
        return curr
