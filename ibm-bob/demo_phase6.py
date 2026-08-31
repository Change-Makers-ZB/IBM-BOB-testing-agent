"""
Phase 6 Data Flow Intelligence Engine — End-to-End Verification Demo.

Demonstrates:
1. Constructing sample Control Flow Graph (Phase 5).
2. Extracting Definitions & Uses (Phase 6).
3. Computing Reaching Definitions (Forward Fixpoint).
4. Computing Live Variables & Lifetime Ranges (Backward Fixpoint).
5. Extracting Parameter, Return, Closure & Global Data-Flow Edges.
6. Calculating Data-Flow Metrics & Diagnostic Warnings.
"""

from __future__ import annotations

import asyncio
from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge, ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import DataDefinition, DataUse, DefinitionType, UseType
from app.analysis.dataflow.def_use_extractor import DefUseExtractor
from app.analysis.dataflow.interprocedural import InterproceduralAnalyzer
from app.analysis.dataflow.live_variables import LiveVariablesAnalyzer
from app.analysis.dataflow.metrics import DataFlowMetricsCalculator
from app.analysis.dataflow.reaching_definitions import ReachingDefinitionsAnalyzer


def run_phase6_demo():
    print("=" * 60)
    print("IBM BOB — PHASE 6 DATA FLOW INTELLIGENCE ENGINE DEMO")
    print("=" * 60)

    # 1. Setup sample CFG (Function with Branching)
    cfg = InMemCFG(
        cfg_id="cfg_demo_p6",
        scan_id="scan_demo_p6",
        file_id="file_demo.py",
        symbol_id="sym_process_payment",
        name="process_payment",
        entry_block_id="b_entry",
        exit_block_id="b_exit",
    )

    b_entry = BasicBlock(block_id="b_entry", cfg_id=cfg.cfg_id, sequence_number=0, block_type="ENTRY", start_line=1)
    b_cond = BasicBlock(block_id="b_cond", cfg_id=cfg.cfg_id, sequence_number=1, block_type="CONDITION", start_line=3)
    b_then = BasicBlock(block_id="b_then", cfg_id=cfg.cfg_id, sequence_number=2, block_type="NORMAL", start_line=5)
    b_else = BasicBlock(block_id="b_else", cfg_id=cfg.cfg_id, sequence_number=3, block_type="NORMAL", start_line=8)
    b_join = BasicBlock(block_id="b_join", cfg_id=cfg.cfg_id, sequence_number=4, block_type="NORMAL", start_line=11)
    b_exit = BasicBlock(block_id="b_exit", cfg_id=cfg.cfg_id, sequence_number=5, block_type="RETURN", start_line=15)


    cfg.blocks = {
        "b_entry": b_entry,
        "b_cond": b_cond,
        "b_then": b_then,
        "b_else": b_else,
        "b_join": b_join,
        "b_exit": b_exit,
    }

    cfg.edges = [
        ControlFlowEdge(edge_id="e1", cfg_id=cfg.cfg_id, source_block_id="b_entry", target_block_id="b_cond"),
        ControlFlowEdge(edge_id="e2", cfg_id=cfg.cfg_id, source_block_id="b_cond", target_block_id="b_then"),
        ControlFlowEdge(edge_id="e3", cfg_id=cfg.cfg_id, source_block_id="b_cond", target_block_id="b_else"),
        ControlFlowEdge(edge_id="e4", cfg_id=cfg.cfg_id, source_block_id="b_then", target_block_id="b_join"),
        ControlFlowEdge(edge_id="e5", cfg_id=cfg.cfg_id, source_block_id="b_else", target_block_id="b_join"),
        ControlFlowEdge(edge_id="e6", cfg_id=cfg.cfg_id, source_block_id="b_join", target_block_id="b_exit"),
    ]

    # 2. Extract Definitions and Uses
    defs = [
        DataDefinition(
            definition_id="def_amount",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_entry",
            symbol_id="sym_amount",
            symbol_name="amount",
            definition_type=DefinitionType.PARAMETER.value,
            source_line=1,
        ),
        DataDefinition(
            definition_id="def_tax_then",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_then",
            symbol_id="sym_tax",
            symbol_name="tax",
            definition_type=DefinitionType.ASSIGNMENT.value,
            source_line=6,
        ),
        DataDefinition(
            definition_id="def_tax_else",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_else",
            symbol_id="sym_tax",
            symbol_name="tax",
            definition_type=DefinitionType.ASSIGNMENT.value,
            source_line=9,
        ),
        DataDefinition(
            definition_id="def_total",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_join",
            symbol_id="sym_total",
            symbol_name="total",
            definition_type=DefinitionType.ASSIGNMENT.value,
            source_line=12,
        ),
    ]

    uses = [
        DataUse(
            use_id="use_amount_cond",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_cond",
            symbol_id="sym_amount",
            symbol_name="amount",
            use_type=UseType.CONDITION.value,
            source_line=3,
        ),
        DataUse(
            use_id="use_amount_join",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_join",
            symbol_id="sym_amount",
            symbol_name="amount",
            use_type=UseType.READ.value,
            source_line=12,
        ),
        DataUse(
            use_id="use_tax_join",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_join",
            symbol_id="sym_tax",
            symbol_name="tax",
            use_type=UseType.READ.value,
            source_line=12,
        ),
        DataUse(
            use_id="use_total_ret",
            scan_id=cfg.scan_id,
            cfg_id=cfg.cfg_id,
            block_id="b_exit",
            symbol_id="sym_total",
            symbol_name="total",
            use_type=UseType.RETURN.value,
            source_line=15,
        ),
    ]

    print(f"\n1. Extracted Definitions: {len(defs)}")
    for d in defs:
        print(f"   * [{d.definition_type}] '{d.symbol_name}' at line {d.source_line} (Block: {d.block_id})")

    print(f"\n2. Extracted Uses: {len(uses)}")
    for u in uses:
        print(f"   * [{u.use_type}] '{u.symbol_name}' at line {u.source_line} (Block: {u.block_id})")

    # 3. Reaching Definitions Analysis
    reaching_analyzer = ReachingDefinitionsAnalyzer()
    in_reach, out_reach, chains = reaching_analyzer.analyze(cfg, defs, uses)

    print(f"\n3. Reaching Definitions & Def-Use Chains ({len(chains)} chains):")
    for c in chains:
        print(f"   * Chain: Def '{c.definition_id}' -> Use '{c.use_id}' (Symbol: {c.symbol_id}) at block {c.block_id}")

    # 4. Live Variables Analysis
    live_analyzer = LiveVariablesAnalyzer()
    live_in, live_out, lifetimes = live_analyzer.analyze(cfg, defs, uses)

    print(f"\n4. Variable Lifetimes ({len(lifetimes)} symbols):")
    for lt in lifetimes:
        print(f"   * Variable '{lt.symbol_name}': First Def L{lt.first_definition_line}, Last Use L{lt.last_use_line}, Live Blocks: {lt.live_blocks}")

    # 5. Interprocedural & Function Summary
    call_sites = [
        {
            "id": "site_1",
            "caller_symbol_id": "sym_checkout",
            "callee_symbol_id": "sym_process_payment",
            "callee_name": "process_payment",
            "start_line": 20,
        }
    ]
    interproc = InterproceduralAnalyzer()
    flow_edges, closures, summaries = interproc.analyze_interprocedural_flow(
        cfg.scan_id, [cfg], defs, uses, call_sites=call_sites
    )

    print(f"\n5. Interprocedural Value Flow Edges ({len(flow_edges)} edges):")
    for e in flow_edges:
        print(f"   * [{e.edge_type}] {e.source_symbol_id} -> {e.target_symbol_id} (Confidence: {e.confidence})")

    # 6. Metrics & Diagnostics
    metrics_calc = DataFlowMetricsCalculator()
    diagnostics, metrics = metrics_calc.compute_diagnostics_and_metrics(
        cfg.scan_id, [cfg], defs, uses, chains, flow_edges, lifetimes, in_reach
    )

    print("\n6. Data Flow Metrics & Diagnostics:")
    print(f"   * Total Defs: {metrics.total_definitions}")
    print(f"   * Total Uses: {metrics.total_uses}")
    print(f"   * Def-Use Chains: {metrics.total_def_use_edges}")
    print(f"   * Data Flow Complexity Index: {metrics.data_flow_complexity_index:.1f}")
    print(f"   * Diagnostic Issues: {len(diagnostics)}")
    for diag in diagnostics:
        print(f"     - [{diag.issue_type}] {diag.message}")

    print("\n" + "=" * 60)
    print("PHASE 6 DATA FLOW INTELLIGENCE ENGINE DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 60)



if __name__ == "__main__":
    run_phase6_demo()
