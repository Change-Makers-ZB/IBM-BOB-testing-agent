"""Reaching Definitions Analysis — Forward data-flow analysis."""

from __future__ import annotations

from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import DataDefinition, DataUse, DefUseChain
from app.analysis.dataflow.engine import (
    AnalysisDirection,
    ConvergenceResult,
    DataFlowAnalysis,
    DataFlowEngine,
    JoinOperator,
)


class ReachingDefinitionsAnalysis(DataFlowAnalysis[str]):
    """Forward data-flow analysis computing reaching definitions across CFG basic blocks."""

    def __init__(self, cfg: InMemCFG, definitions: list[DataDefinition]) -> None:
        self.cfg = cfg
        self.definitions = definitions

        # Map block_id -> set of definition_ids created in block
        self.gen_sets: dict[str, set[str]] = {b_id: set() for b_id in cfg.blocks}
        # Map block_id -> set of definition_ids killed by block
        self.kill_sets: dict[str, set[str]] = {b_id: set() for b_id in cfg.blocks}

        # Group definitions by symbol
        symbol_defs: dict[str, set[str]] = {}
        for d in definitions:
            symbol_defs.setdefault(d.symbol_id, set()).add(d.definition_id)

        # Group definitions by block
        block_defs: dict[str, list[DataDefinition]] = {}
        for d in definitions:
            block_defs.setdefault(d.block_id, []).append(d)

        for b_id, b_defs in block_defs.items():
            if b_id not in self.gen_sets:
                continue

            # Find last definition per symbol in this block
            sym_last_def: dict[str, DataDefinition] = {}
            for d in b_defs:
                sym_last_def[d.symbol_id] = d

            # GEN set = last definition per symbol in block
            gen_ids = {d.definition_id for d in sym_last_def.values()}
            self.gen_sets[b_id] = gen_ids

            # KILL set = all other definitions of symbols defined in this block
            kill_ids = set()
            for sym_id in sym_last_def:
                all_sym_defs = symbol_defs.get(sym_id, set())
                kill_ids.update(all_sym_defs - {sym_last_def[sym_id].definition_id})
            self.kill_sets[b_id] = kill_ids

    @property
    def direction(self) -> AnalysisDirection:
        return AnalysisDirection.FORWARD

    @property
    def join_operator(self) -> JoinOperator:
        return JoinOperator.UNION

    def initial_state(self) -> set[str]:
        return set()

    def get_gen_set(self, block_id: str, cfg: InMemCFG) -> set[str]:
        return self.gen_sets.get(block_id, set())

    def get_kill_set(self, block_id: str, cfg: InMemCFG) -> set[str]:
        return self.kill_sets.get(block_id, set())


class ReachingDefinitionsAnalyzer:
    """Orchestrates Reaching Definitions fixpoint analysis and Def-Use chain construction."""

    def analyze(
        self,
        cfg: InMemCFG,
        definitions: list[DataDefinition],
        uses: list[DataUse],
    ) -> tuple[dict[str, set[str]], dict[str, set[str]], list[DefUseChain]]:
        """Run Reaching Definitions analysis and construct Def-Use chains.

        Returns:
            Tuple of (in_reaching_defs, out_reaching_defs, def_use_chains).
        """
        analysis = ReachingDefinitionsAnalysis(cfg, definitions)
        engine = DataFlowEngine()
        in_reaching, out_reaching, _ = engine.solve(cfg, analysis)

        def_map = {d.definition_id: d for d in definitions}
        def_use_chains: list[DefUseChain] = []

        # For every use in a block, connect it to reaching definitions of the same symbol
        for u in uses:
            block_in_defs = in_reaching.get(u.block_id, set())
            for def_id in block_in_defs:
                d = def_map.get(def_id)
                if d and d.symbol_id == u.symbol_id:
                    def_use_chains.append(
                        DefUseChain(
                            scan_id=cfg.scan_id,
                            definition_id=d.definition_id,
                            use_id=u.use_id,
                            symbol_id=u.symbol_id,
                            cfg_id=cfg.cfg_id,
                            block_id=u.block_id,
                        )
                    )

        return in_reaching, out_reaching, def_use_chains
