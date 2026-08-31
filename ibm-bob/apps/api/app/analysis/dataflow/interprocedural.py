"""Interprocedural Data-Flow Analyzer — Parameter flow, return flow, closures & global reads/writes."""

from __future__ import annotations

import uuid
from typing import Any

from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import (
    ClosureCapture,
    DataDefinition,
    DataDependencyType,
    DataFlowConfidence,
    DataFlowEdge,
    DataFlowStatus,
    DataUse,
    DefinitionType,
    FunctionDataFlowSummary,
    UseType,
)


class InterproceduralAnalyzer:
    """Computes parameter flow, return flow, closure captures, and function summaries."""

    def analyze_interprocedural_flow(
        self,
        scan_id: str,
        cfgs: list[InMemCFG],
        all_definitions: list[DataDefinition],
        all_uses: list[DataUse],
        call_sites: list[dict[str, Any]] | None = None,
        call_edges: list[dict[str, Any]] | None = None,
        max_depth: int = 5,
    ) -> tuple[list[DataFlowEdge], list[ClosureCapture], list[FunctionDataFlowSummary]]:
        """Perform interprocedural analysis across functions up to bounded depth."""
        edges: list[DataFlowEdge] = []
        closures: list[ClosureCapture] = []
        summaries: list[FunctionDataFlowSummary] = []

        call_sites = call_sites or []
        call_edges = call_edges or []

        # Map cfg_id -> CFG
        cfg_map = {c.cfg_id: c for c in cfgs}

        # Extract intra-procedural assignment edges (def -> def or use -> def)
        for c in cfgs:
            c_defs = [d for d in all_definitions if d.cfg_id == c.cfg_id]
            c_uses = [u for u in all_uses if u.cfg_id == c.cfg_id]
            intra_edges, c_closures = self._analyze_single_cfg_flow(c, c_defs, c_uses)
            edges.extend(intra_edges)
            closures.extend(c_closures)

            # Build function summary
            summary = self._build_function_summary(c, c_defs, c_uses, intra_edges)
            summaries.append(summary)

        # Interprocedural parameter and return flow via Call Sites & Call Edges
        for site in call_sites:
            caller_symbol = site.get("caller_symbol_id")
            callee_symbol = site.get("callee_symbol_id")
            callee_name = site.get("callee_name", "unknown")

            if caller_symbol and callee_symbol:
                # Parameter flow: caller argument -> callee parameter
                edges.append(
                    DataFlowEdge(
                        scan_id=scan_id,
                        source_entity_id=str(site.get("id", uuid.uuid4())),
                        target_entity_id=callee_symbol,
                        edge_type=DataDependencyType.PARAMETER_FLOW.value,
                        source_symbol_id=caller_symbol,
                        target_symbol_id=callee_symbol,
                        source_line=site.get("start_line", 0),
                        target_line=site.get("start_line", 0),
                        confidence=DataFlowConfidence.HIGH.value,
                        status=DataFlowStatus.RESOLVED.value,
                        metadata_json={"callee_name": callee_name},
                    )
                )

                # Return flow: callee return -> caller assignment
                edges.append(
                    DataFlowEdge(
                        scan_id=scan_id,
                        source_entity_id=callee_symbol,
                        target_entity_id=str(site.get("id", uuid.uuid4())),
                        edge_type=DataDependencyType.RETURN_FLOW.value,
                        source_symbol_id=callee_symbol,
                        target_symbol_id=caller_symbol,
                        source_line=site.get("start_line", 0),
                        target_line=site.get("start_line", 0),
                        confidence=DataFlowConfidence.HIGH.value,
                        status=DataFlowStatus.RESOLVED.value,
                        metadata_json={"callee_name": callee_name},
                    )
                )

        return edges, closures, summaries

    def _analyze_single_cfg_flow(
        self,
        cfg: InMemCFG,
        defs: list[DataDefinition],
        uses: list[DataUse],
    ) -> tuple[list[DataFlowEdge], list[ClosureCapture]]:
        edges: list[DataFlowEdge] = []
        closures: list[ClosureCapture] = []

        # Connect assignment definitions in same basic block
        defs_by_block: dict[str, list[DataDefinition]] = {}
        for d in defs:
            defs_by_block.setdefault(d.block_id, []).append(d)

        uses_by_block: dict[str, list[DataUse]] = {}
        for u in uses:
            uses_by_block.setdefault(u.block_id, []).append(u)

        for b_id, b_defs in defs_by_block.items():
            b_uses = uses_by_block.get(b_id, [])
            for d in b_defs:
                for u in b_uses:
                    if d.symbol_id == u.symbol_id:
                        edge_type = DataDependencyType.ASSIGNMENT_FLOW.value
                        if d.definition_type == DefinitionType.AUGMENTED_ASSIGNMENT.value:
                            edge_type = DataDependencyType.TRANSFORMATION_FLOW.value

                        edges.append(
                            DataFlowEdge(
                                scan_id=cfg.scan_id,
                                source_entity_id=u.use_id,
                                target_entity_id=d.definition_id,
                                edge_type=edge_type,
                                source_symbol_id=u.symbol_id,
                                target_symbol_id=d.symbol_id,
                                source_line=u.source_line,
                                target_line=d.source_line,
                                confidence=DataFlowConfidence.EXACT.value,
                                status=DataFlowStatus.RESOLVED.value,
                            )
                        )

        # Detect closures: uses of symbols not defined within local CFG
        local_symbol_ids = {d.symbol_id for d in defs}
        for u in uses:
            if u.symbol_id not in local_symbol_ids and not u.symbol_id.startswith("sym_"):
                closures.append(
                    ClosureCapture(
                        scan_id=cfg.scan_id,
                        outer_symbol_id=u.symbol_id,
                        inner_symbol_id=cfg.symbol_id or cfg.cfg_id,
                        captured_symbol_name=u.symbol_name,
                        source_location=f"{cfg.name}:{u.source_line}",
                    )
                )
                edges.append(
                    DataFlowEdge(
                        scan_id=cfg.scan_id,
                        source_entity_id=u.symbol_id,
                        target_entity_id=cfg.symbol_id or cfg.cfg_id,
                        edge_type=DataDependencyType.CLOSURE_FLOW.value,
                        source_symbol_id=u.symbol_id,
                        target_symbol_id=cfg.symbol_id or cfg.cfg_id,
                        source_line=u.source_line,
                        target_line=u.source_line,
                        confidence=DataFlowConfidence.HIGH.value,
                        status=DataFlowStatus.RESOLVED.value,
                    )
                )

        return edges, closures

    def _build_function_summary(
        self,
        cfg: InMemCFG,
        defs: list[DataDefinition],
        uses: list[DataUse],
        edges: list[DataFlowEdge],
    ) -> FunctionDataFlowSummary:
        params = [d.symbol_name for d in defs if d.definition_type == DefinitionType.PARAMETER.value]
        returns = [u.symbol_name for u in uses if u.use_type == UseType.RETURN.value]

        # Identify global reads/writes
        global_reads = [u.symbol_name for u in uses if u.symbol_name.isupper()]
        global_writes = [d.symbol_name for d in defs if d.symbol_name.isupper()]

        field_reads = [u.symbol_name for u in uses if u.use_type == UseType.ATTRIBUTE.value or "." in u.symbol_name]
        field_writes = [
            d.symbol_name
            for d in defs
            if d.definition_type in (DefinitionType.FIELD_ASSIGNMENT.value, DefinitionType.PROPERTY_ASSIGNMENT.value)
        ]

        may_throw = any(b.block_type in ("EXCEPTION", "THROW") for b in cfg.blocks.values())

        return FunctionDataFlowSummary(
            symbol_id=cfg.symbol_id or cfg.cfg_id,
            function_name=cfg.name or "func",
            scan_id=cfg.scan_id,
            parameters=params,
            return_dependencies=returns,
            global_reads=list(set(global_reads)),
            global_writes=list(set(global_writes)),
            field_reads=list(set(field_reads)),
            field_writes=list(set(field_writes)),
            may_throw=may_throw,
            data_flow_edges_count=len(edges),
        )
