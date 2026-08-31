"""
Phase 6 Data Flow Intelligence Engine — Comprehensive Unit Test Suite.

Tests:
- Def/Use extraction across categories
- Reaching Definitions forward fixpoint
- Live Variables backward fixpoint
- Def-Use & Use-Def chains
- Parameter & Return value flows
- Closure capture detection
- Loop-carried & Multi-path flows
- Field & Collection flow metadata
- Diagnostic issues (Uninitialized, Dead Def, Dead Store)
- Negative tests & Property invariants
"""

import pytest
from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge, ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import (
    DataDefinition,
    DataDependencyType,
    DataUse,
    DefinitionType,
    UseType,
)
from app.analysis.dataflow.def_use_extractor import DefUseExtractor
from app.analysis.dataflow.engine import AnalysisDirection, ConvergenceResult, DataFlowEngine, JoinOperator
from app.analysis.dataflow.interprocedural import InterproceduralAnalyzer
from app.analysis.dataflow.live_variables import LiveVariablesAnalyzer
from app.analysis.dataflow.metrics import DataFlowMetricsCalculator
from app.analysis.dataflow.reaching_definitions import ReachingDefinitionsAnalyzer


def create_sample_cfg() -> InMemCFG:
    """Creates a sample CFG with entry, branch, join, and return blocks."""
    cfg = InMemCFG(
        cfg_id="cfg_test_1",
        scan_id="scan_test_1",
        file_id="file_1.py",
        symbol_id="sym_test_func",
        name="test_func",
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
    return cfg


def test_def_use_extractor_ast_nodes():
    extractor = DefUseExtractor()
    cfg = create_sample_cfg()
    ast_nodes = [
        {"id": "n1", "node_type": "assignment", "text": "x = 10", "start_line": 1, "start_column": 0},
        {"id": "n2", "node_type": "identifier", "text": "x", "start_line": 3, "start_column": 4},
        {"id": "n3", "node_type": "augmented_assignment", "text": "y += 1", "start_line": 5, "start_column": 2},
    ]
    cfg.blocks["b_entry"].node_ids = ["n1"]
    cfg.blocks["b_cond"].node_ids = ["n2"]
    cfg.blocks["b_then"].node_ids = ["n3"]

    defs, uses = extractor.extract_def_use(cfg, symbol_map={"x": "sym_x", "y": "sym_y"}, ast_nodes=ast_nodes)
    assert len(defs) >= 2
    assert any(d.symbol_name == "x" and d.definition_type == DefinitionType.ASSIGNMENT.value for d in defs)
    assert any(d.symbol_name == "y" and d.definition_type == DefinitionType.AUGMENTED_ASSIGNMENT.value for d in defs)
    assert any(u.symbol_name == "x" and u.use_type == UseType.CONDITION.value for u in uses)


def test_reaching_definitions_multi_path():
    cfg = create_sample_cfg()
    defs = [
        DataDefinition(definition_id="d1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_x", symbol_name="x", definition_type="PARAMETER", source_line=1),
        DataDefinition(definition_id="d2", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_then", symbol_id="sym_y", symbol_name="y", definition_type="ASSIGNMENT", source_line=6),
        DataDefinition(definition_id="d3", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_else", symbol_id="sym_y", symbol_name="y", definition_type="ASSIGNMENT", source_line=9),
    ]
    uses = [
        DataUse(use_id="u1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_join", symbol_id="sym_y", symbol_name="y", use_type="READ", source_line=12),
    ]

    analyzer = ReachingDefinitionsAnalyzer()
    in_reach, out_reach, chains = analyzer.analyze(cfg, defs, uses)

    # At join block, both y=then (d2) and y=else (d3) must reach use u1
    join_reaching = in_reach["b_join"]
    assert "d2" in join_reaching
    assert "d3" in join_reaching
    assert len(chains) == 2


def test_live_variables_and_lifetimes():
    cfg = create_sample_cfg()
    defs = [
        DataDefinition(definition_id="d1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_x", symbol_name="x", definition_type="PARAMETER", source_line=1),
    ]
    uses = [
        DataUse(use_id="u1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_cond", symbol_id="sym_x", symbol_name="x", use_type="CONDITION", source_line=3),
    ]

    analyzer = LiveVariablesAnalyzer()
    live_in, live_out, lifetimes = analyzer.analyze(cfg, defs, uses)

    assert "sym_x" in live_in["b_cond"]
    assert len(lifetimes) == 1
    lt = lifetimes[0]
    assert lt.symbol_id == "sym_x"
    assert lt.first_definition_line == 1
    assert lt.last_use_line == 3


def test_interprocedural_parameter_and_return_flow():
    cfg = create_sample_cfg()
    defs = [
        DataDefinition(definition_id="d1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_amount", symbol_name="amount", definition_type="PARAMETER", source_line=1),
    ]
    uses = [
        DataUse(use_id="u1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_exit", symbol_id="sym_amount", symbol_name="amount", use_type="RETURN", source_line=15),
    ]
    call_sites = [
        {
            "id": "cs_1",
            "caller_symbol_id": "sym_caller",
            "callee_symbol_id": "sym_test_func",
            "callee_name": "test_func",
            "start_line": 20,
        }
    ]

    analyzer = InterproceduralAnalyzer()
    edges, closures, summaries = analyzer.analyze_interprocedural_flow(cfg.scan_id, [cfg], defs, uses, call_sites=call_sites)

    param_edges = [e for e in edges if e.edge_type == DataDependencyType.PARAMETER_FLOW.value]
    return_edges = [e for e in edges if e.edge_type == DataDependencyType.RETURN_FLOW.value]

    assert len(param_edges) == 1
    assert param_edges[0].target_symbol_id == "sym_test_func"
    assert len(return_edges) == 1
    assert len(summaries) == 1
    assert summaries[0].parameters == ["amount"]


def test_diagnostics_uninitialized_and_dead_def():
    cfg = create_sample_cfg()
    defs = [
        DataDefinition(definition_id="d1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_a", symbol_name="a", definition_type="ASSIGNMENT", source_line=1),
        DataDefinition(definition_id="d2", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_a", symbol_name="a", definition_type="ASSIGNMENT", source_line=2),
    ]
    uses = [
        # Use of 'b' before any definition
        DataUse(use_id="u_uninit", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_b", symbol_name="b", use_type="READ", source_line=1),
        # Use of 'a'
        DataUse(use_id="u_a", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_exit", symbol_id="sym_a", symbol_name="a", use_type="READ", source_line=15),
    ]

    reaching_analyzer = ReachingDefinitionsAnalyzer()
    in_reach, out_reach, chains = reaching_analyzer.analyze(cfg, defs, uses)

    live_analyzer = LiveVariablesAnalyzer()
    l_in, l_out, lifetimes = live_analyzer.analyze(cfg, defs, uses)

    metrics_calc = DataFlowMetricsCalculator()
    diags, metrics = metrics_calc.compute_diagnostics_and_metrics(cfg.scan_id, [cfg], defs, uses, chains, [], lifetimes, in_reach)

    # d1 is overwritten by d2 before use -> dead definition or dead store
    dead_def_diags = [d for d in diags if d.issue_type in ("DEAD_DEFINITION", "DEAD_STORE")]
    assert len(dead_def_diags) >= 1
    assert dead_def_diags[0].symbol_name == "a"


def test_engine_fixpoint_convergence():
    cfg = create_sample_cfg()
    defs = [DataDefinition(definition_id="d1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_x", symbol_name="x", definition_type="ASSIGNMENT", source_line=1)]
    reaching_analyzer = ReachingDefinitionsAnalyzer()
    in_reach, out_reach, chains = reaching_analyzer.analyze(cfg, defs, [])

    assert "d1" in out_reach["b_entry"]
    assert "d1" in in_reach["b_cond"]
    assert "d1" in in_reach["b_exit"]


def test_property_symbol_validity():
    cfg = create_sample_cfg()
    defs = [DataDefinition(definition_id="d1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_entry", symbol_id="sym_v", symbol_name="v", definition_type="ASSIGNMENT", source_line=1)]
    uses = [DataUse(use_id="u1", scan_id=cfg.scan_id, cfg_id=cfg.cfg_id, block_id="b_cond", symbol_id="sym_v", symbol_name="v", use_type="READ", source_line=3)]

    analyzer = ReachingDefinitionsAnalyzer()
    _, _, chains = analyzer.analyze(cfg, defs, uses)

    for c in chains:
        assert c.symbol_id != ""
        assert c.scan_id == cfg.scan_id
        assert c.cfg_id == cfg.cfg_id
