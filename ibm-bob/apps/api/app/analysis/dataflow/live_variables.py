"""Live Variables Analysis — Backward data-flow analysis."""

from __future__ import annotations

from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import DataDefinition, DataUse, VariableLifetime
from app.analysis.dataflow.engine import (
    AnalysisDirection,
    DataFlowAnalysis,
    DataFlowEngine,
    JoinOperator,
)


class LiveVariablesAnalysis(DataFlowAnalysis[str]):
    """Backward data-flow analysis computing live variable sets across CFG basic blocks."""

    def __init__(
        self,
        cfg: InMemCFG,
        definitions: list[DataDefinition],
        uses: list[DataUse],
    ) -> None:
        self.cfg = cfg

        # Map block_id -> set of symbol_ids used in block before definition
        self.use_sets: dict[str, set[str]] = {b_id: set() for b_id in cfg.blocks}
        # Map block_id -> set of symbol_ids defined in block
        self.def_sets: dict[str, set[str]] = {b_id: set() for b_id in cfg.blocks}

        # Populate def sets
        for d in definitions:
            if d.block_id in self.def_sets:
                self.def_sets[d.block_id].add(d.symbol_id)

        # Populate use sets (symbols used before defined in block)
        for u in uses:
            if u.block_id in self.use_sets:
                if u.symbol_id not in self.def_sets[u.block_id]:
                    self.use_sets[u.block_id].add(u.symbol_id)

    @property
    def direction(self) -> AnalysisDirection:
        return AnalysisDirection.BACKWARD

    @property
    def join_operator(self) -> JoinOperator:
        return JoinOperator.UNION

    def initial_state(self) -> set[str]:
        return set()

    def get_gen_set(self, block_id: str, cfg: InMemCFG) -> set[str]:
        return self.use_sets.get(block_id, set())

    def get_kill_set(self, block_id: str, cfg: InMemCFG) -> set[str]:
        return self.def_sets.get(block_id, set())


class LiveVariablesAnalyzer:
    """Orchestrates Live Variables backward analysis and Variable Lifetime computation."""

    def analyze(
        self,
        cfg: InMemCFG,
        definitions: list[DataDefinition],
        uses: list[DataUse],
    ) -> tuple[dict[str, set[str]], dict[str, set[str]], list[VariableLifetime]]:
        """Run Live Variables analysis and calculate lifetime metrics.

        Returns:
            Tuple of (live_in, live_out, variable_lifetimes).
        """
        analysis = LiveVariablesAnalysis(cfg, definitions, uses)
        engine = DataFlowEngine()
        live_in, live_out, _ = engine.solve(cfg, analysis)

        # Group definitions and uses by symbol
        sym_defs: dict[str, list[DataDefinition]] = {}
        for d in definitions:
            sym_defs.setdefault(d.symbol_id, []).append(d)

        sym_uses: dict[str, list[DataUse]] = {}
        for u in uses:
            sym_uses.setdefault(u.symbol_id, []).append(u)

        all_symbols = set(sym_defs.keys()) | set(sym_uses.keys())
        lifetimes: list[VariableLifetime] = []

        exit_block_id = cfg.exit_block_id

        for sym_id in all_symbols:
            defs = sym_defs.get(sym_id, [])
            u_list = sym_uses.get(sym_id, [])

            sym_name = defs[0].symbol_name if defs else (u_list[0].symbol_name if u_list else sym_id)

            first_def_line = min((d.source_line for d in defs), default=0)
            last_use_line = max((u.source_line for u in u_list), default=0)

            # Find all blocks where symbol is live
            live_blocks = [
                b_id
                for b_id in cfg.blocks
                if sym_id in live_in.get(b_id, set()) or sym_id in live_out.get(b_id, set())
            ]

            start_block = defs[0].block_id if defs else (u_list[0].block_id if u_list else None)
            end_block = u_list[-1].block_id if u_list else (defs[-1].block_id if defs else None)

            is_live_exit = bool(exit_block_id and sym_id in live_out.get(exit_block_id, set()))

            lifetimes.append(
                VariableLifetime(
                    symbol_id=sym_id,
                    symbol_name=sym_name,
                    scan_id=cfg.scan_id,
                    cfg_id=cfg.cfg_id,
                    start_block_id=start_block,
                    end_block_id=end_block,
                    first_definition_line=first_def_line,
                    last_use_line=last_use_line,
                    live_blocks=live_blocks,
                    is_live_at_exit=is_live_exit,
                )
            )

        return live_in, live_out, lifetimes
