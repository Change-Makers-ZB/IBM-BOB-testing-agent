"""CallResolver — resolves detected call sites to target Symbol records."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.analysis.symbol.stdlib_registry import StandardLibraryRegistry
from app.models.call_site import CallKind, CallResolutionStatus, DispatchKind
from app.models.symbol import Symbol, SymbolKind


@dataclass
class ResolvedCallTarget:
    callee_symbol_id: str | None
    resolution_status: str
    resolution_reason: str
    dispatch_kind: str
    confidence: float = 1.0


class CallResolver:
    """Resolves raw call sites against Phase 3 symbol tables and module dependencies."""

    def __init__(self, stdlib_registry: StandardLibraryRegistry | None = None) -> None:
        self.stdlib_registry = stdlib_registry or StandardLibraryRegistry()

    def resolve_call_site(
        self,
        callee_name: str,
        receiver_name: str | None,
        call_kind: str,
        caller_symbol_id: str | None,
        file_symbols: list[Symbol],
        all_scan_symbols: list[Symbol] | dict[str, list[Symbol]],
        language: str,
    ) -> ResolvedCallTarget:
        """Resolve a single call site to a target symbol ID and dispatch classification."""

        # 1. Standard Library Check
        if self.stdlib_registry.is_stdlib(language, callee_name) or (
            receiver_name and self.stdlib_registry.is_stdlib(language, receiver_name)
        ):
            return ResolvedCallTarget(
                callee_symbol_id=None,
                resolution_status=CallResolutionStatus.EXTERNAL.value,
                resolution_reason=f"Standard library call ({callee_name})",
                dispatch_kind=DispatchKind.STATIC.value,
                confidence=1.0,
            )

        # 2. Local Scope / File Symbol Lookup
        local_matches = [
            s for s in file_symbols
            if s.name == callee_name and s.symbol_kind in (
                SymbolKind.FUNCTION.value, SymbolKind.METHOD.value, SymbolKind.IMPORT_ALIAS.value, SymbolKind.CLASS.value
            )
        ]

        if len(local_matches) == 1:
            target = local_matches[0]
            dispatch = DispatchKind.DIRECT.value if call_kind == CallKind.FUNCTION_CALL.value else DispatchKind.VIRTUAL.value
            return ResolvedCallTarget(
                callee_symbol_id=target.id,
                resolution_status=CallResolutionStatus.RESOLVED.value,
                resolution_reason="Resolved to local symbol",
                dispatch_kind=dispatch,
                confidence=1.0,
            )
        elif len(local_matches) > 1:
            return ResolvedCallTarget(
                callee_symbol_id=local_matches[0].id,
                resolution_status=CallResolutionStatus.AMBIGUOUS.value,
                resolution_reason=f"Multiple local symbol candidates ({len(local_matches)})",
                dispatch_kind=DispatchKind.OVERRIDDEN.value,
                confidence=0.5,
            )

        # 3. Project-wide Qualified Name Search (O(1) dictionary lookup)
        if isinstance(all_scan_symbols, dict):
            global_candidates = all_scan_symbols.get(callee_name, [])
        else:
            global_candidates = [s for s in all_scan_symbols if s.name == callee_name]

        global_matches = [
            s for s in global_candidates
            if s.symbol_kind in (
                SymbolKind.FUNCTION.value, SymbolKind.METHOD.value, SymbolKind.CLASS.value
            )
        ]

        if len(global_matches) == 1:
            return ResolvedCallTarget(
                callee_symbol_id=global_matches[0].id,
                resolution_status=CallResolutionStatus.RESOLVED.value,
                resolution_reason="Resolved via global qualified name match",
                dispatch_kind=DispatchKind.STATIC.value,
                confidence=0.9,
            )
        elif len(global_matches) > 1:
            return ResolvedCallTarget(
                callee_symbol_id=global_matches[0].id,
                resolution_status=CallResolutionStatus.AMBIGUOUS.value,
                resolution_reason=f"Multiple global symbol candidates ({len(global_matches)})",
                dispatch_kind=DispatchKind.INTERFACE.value,
                confidence=0.5,
            )

        # 4. Receiver Unknown / Dynamic Fallback
        if receiver_name:
            return ResolvedCallTarget(
                callee_symbol_id=None,
                resolution_status=CallResolutionStatus.DYNAMIC.value,
                resolution_reason=f"Dynamic method call on receiver '{receiver_name}'",
                dispatch_kind=DispatchKind.DYNAMIC.value,
                confidence=0.3,
            )

        # 5. Unresolved External
        return ResolvedCallTarget(
            callee_symbol_id=None,
            resolution_status=CallResolutionStatus.UNRESOLVED.value,
            resolution_reason=f"Unresolved call to '{callee_name}'",
            dispatch_kind=DispatchKind.UNKNOWN.value,
            confidence=0.0,
        )
