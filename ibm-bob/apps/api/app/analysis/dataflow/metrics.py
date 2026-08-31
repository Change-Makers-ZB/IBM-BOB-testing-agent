"""Data Flow Metrics & Diagnostic Analyzer — Uninitialized uses, dead definitions, dead stores & complexity index."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import (
    DataDefinition,
    DataFlowEdge,
    DataUse,
    DefUseChain,
    VariableLifetime,
)


@dataclass
class DiagnosticIssue:
    """Represents a data-flow diagnostic warning or issue."""

    issue_type: str  # POSSIBLE_UNINITIALIZED_USE, DEAD_DEFINITION, DEAD_STORE
    symbol_id: str
    symbol_name: str
    scan_id: str
    cfg_id: str
    block_id: str
    source_line: int
    message: str


@dataclass
class DataFlowMetricsSummary:
    """Aggregate data-flow statistics for a scan or CFG."""

    scan_id: str = ""
    total_definitions: int = 0
    total_uses: int = 0
    total_def_use_edges: int = 0
    total_use_def_edges: int = 0
    reaching_definition_count: int = 0
    live_variable_count: int = 0
    dead_definition_count: int = 0
    dead_store_count: int = 0
    uninitialized_use_count: int = 0
    parameter_flow_count: int = 0
    return_flow_count: int = 0
    field_flow_count: int = 0
    collection_flow_count: int = 0
    closure_flow_count: int = 0
    global_read_count: int = 0
    global_write_count: int = 0
    dynamic_flow_count: int = 0
    unknown_flow_count: int = 0
    data_flow_complexity_index: float = 0.0


class DataFlowMetricsCalculator:
    """Calculates data-flow metrics and identifies uninitialized uses, dead defs, and dead stores."""

    def compute_diagnostics_and_metrics(
        self,
        scan_id: str,
        cfgs: list[InMemCFG],
        definitions: list[DataDefinition],
        uses: list[DataUse],
        def_use_chains: list[DefUseChain],
        edges: list[DataFlowEdge],
        lifetimes: list[VariableLifetime],
        in_reaching: dict[str, set[str]],
    ) -> tuple[list[DiagnosticIssue], DataFlowMetricsSummary]:
        diagnostics: list[DiagnosticIssue] = []

        used_def_ids = {c.definition_id for c in def_use_chains}
        defined_sym_ids = {d.symbol_id for d in definitions}

        # 1. Detect uninitialized variable uses (uses without any reaching definition)
        for u in uses:
            block_reaching_defs = in_reaching.get(u.block_id, set())
            reaching_syms = {d.symbol_id for d in definitions if d.definition_id in block_reaching_defs}

            if u.symbol_id not in reaching_syms and u.symbol_id in defined_sym_ids:
                diagnostics.append(
                    DiagnosticIssue(
                        issue_type="POSSIBLE_UNINITIALIZED_USE",
                        symbol_id=u.symbol_id,
                        symbol_name=u.symbol_name,
                        scan_id=scan_id,
                        cfg_id=u.cfg_id,
                        block_id=u.block_id,
                        source_line=u.source_line,
                        message=f"Variable '{u.symbol_name}' may be used at line {u.source_line} before definition.",
                    )
                )

        # 2. Detect dead definitions and dead stores
        for d in definitions:
            if d.definition_id not in used_def_ids and d.definition_type != "PARAMETER":
                is_dead_store = any(
                    lt.symbol_id == d.symbol_id and not lt.is_live_at_exit for lt in lifetimes
                )

                issue_type = "DEAD_STORE" if is_dead_store else "DEAD_DEFINITION"
                msg = (
                    f"Assigned value for '{d.symbol_name}' at line {d.source_line} is never used."
                    if is_dead_store
                    else f"Definition of '{d.symbol_name}' at line {d.source_line} is overwritten or dead."
                )

                diagnostics.append(
                    DiagnosticIssue(
                        issue_type=issue_type,
                        symbol_id=d.symbol_id,
                        symbol_name=d.symbol_name,
                        scan_id=scan_id,
                        cfg_id=d.cfg_id,
                        block_id=d.block_id,
                        source_line=d.source_line,
                        message=msg,
                    )
                )

        # 3. Calculate aggregate metrics
        uninit_cnt = sum(1 for diag in diagnostics if diag.issue_type == "POSSIBLE_UNINITIALIZED_USE")
        dead_def_cnt = sum(1 for diag in diagnostics if diag.issue_type == "DEAD_DEFINITION")
        dead_store_cnt = sum(1 for diag in diagnostics if diag.issue_type == "DEAD_STORE")

        param_cnt = sum(1 for e in edges if e.edge_type == "PARAMETER_FLOW")
        ret_cnt = sum(1 for e in edges if e.edge_type == "RETURN_FLOW")
        field_cnt = sum(1 for e in edges if e.edge_type == "FIELD_FLOW")
        closure_cnt = sum(1 for e in edges if e.edge_type == "CLOSURE_FLOW")

        # Formula: Complexity = defs + uses + chains + 2*uninit + 2*dead_stores
        complexity_index = float(
            len(definitions)
            + len(uses)
            + len(def_use_chains)
            + (2 * uninit_cnt)
            + (2 * dead_store_cnt)
        )

        metrics = DataFlowMetricsSummary(
            scan_id=scan_id,
            total_definitions=len(definitions),
            total_uses=len(uses),
            total_def_use_edges=len(def_use_chains),
            total_use_def_edges=len(def_use_chains),
            reaching_definition_count=len(in_reaching),
            live_variable_count=len(lifetimes),
            dead_definition_count=dead_def_cnt,
            dead_store_count=dead_store_cnt,
            uninitialized_use_count=uninit_cnt,
            parameter_flow_count=param_cnt,
            return_flow_count=ret_cnt,
            field_flow_count=field_cnt,
            closure_flow_count=closure_cnt,
            data_flow_complexity_index=complexity_index,
        )

        return diagnostics, metrics
