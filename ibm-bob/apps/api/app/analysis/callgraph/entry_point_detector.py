"""EntryPointDetector — identifies confirmed and possible application entry points."""

from __future__ import annotations

from dataclasses import dataclass

from app.models.symbol import Symbol, SymbolKind


@dataclass
class EntryPointResult:
    symbol_id: str
    symbol_name: str
    qualified_name: str
    entry_point_type: str  # CONFIRMED or POSSIBLE
    reason: str


class EntryPointDetector:
    """Detects main entry points in analyzed repositories."""

    CONFIRMED_MAIN_NAMES = {"main", "Main", "__main__"}

    def detect_entry_points(
        self, symbols: list[Symbol], file_paths: dict[str, str]
    ) -> list[EntryPointResult]:
        results: list[EntryPointResult] = []

        for sym in symbols:
            if sym.symbol_kind in (SymbolKind.FUNCTION.value, SymbolKind.METHOD.value):
                # 1. Confirmed main function
                if sym.name in self.CONFIRMED_MAIN_NAMES:
                    results.append(
                        EntryPointResult(
                            symbol_id=sym.id,
                            symbol_name=sym.name,
                            qualified_name=sym.qualified_name,
                            entry_point_type="ENTRY_POINT_CONFIRMED",
                            reason=f"Standard main entry point function '{sym.name}'",
                        )
                    )
                # 2. Heuristic possible entry points (e.g. app init, handler)
                elif sym.name in ("app", "cli", "run", "start", "execute", "handler"):
                    results.append(
                        EntryPointResult(
                            symbol_id=sym.id,
                            symbol_name=sym.name,
                            qualified_name=sym.qualified_name,
                            entry_point_type="ENTRY_POINT_POSSIBLE",
                            reason=f"Common application entry point pattern '{sym.name}'",
                        )
                    )

        return results
