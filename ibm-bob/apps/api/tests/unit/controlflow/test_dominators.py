"""Unit tests for DominatorAnalyzer in Phase 5 Control Flow Intelligence Engine."""

import pytest
from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge, ControlFlowGraph
from app.analysis.controlflow.dominators import DominatorAnalyzer


def test_dominator_analyzer_sequential() -> None:
    """Test dominators for sequential graph ENTRY -> A -> B -> EXIT."""
    cfg = ControlFlowGraph(
        cfg_id="cfg_seq",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="seq",
        entry_block_id="ENTRY",
        exit_block_id="EXIT",
    )
    cfg.blocks = {
        "ENTRY": BasicBlock("ENTRY", "cfg_seq", 0, is_entry=True),
        "A": BasicBlock("A", "cfg_seq", 1),
        "B": BasicBlock("B", "cfg_seq", 2),
        "EXIT": BasicBlock("EXIT", "cfg_seq", 3, is_exit=True),
    }
    cfg.edges = [
        ControlFlowEdge("e1", "cfg_seq", "ENTRY", "A"),
        ControlFlowEdge("e2", "cfg_seq", "A", "B"),
        ControlFlowEdge("e3", "cfg_seq", "B", "EXIT"),
    ]

    analyzer = DominatorAnalyzer()
    dom = analyzer.compute_dominators(cfg)
    idom = analyzer.compute_immediate_dominators(dom, "ENTRY")

    assert dom["A"] == {"ENTRY", "A"}
    assert dom["B"] == {"ENTRY", "A", "B"}
    assert idom["A"] == "ENTRY"
    assert idom["B"] == "A"


def test_post_dominators_branching() -> None:
    """Test post-dominators for diamond graph ENTRY -> A -> (B, C) -> D -> EXIT."""
    cfg = ControlFlowGraph(
        cfg_id="cfg_diamond",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_2",
        name="diamond",
        entry_block_id="ENTRY",
        exit_block_id="EXIT",
    )
    cfg.blocks = {
        "ENTRY": BasicBlock("ENTRY", "cfg_diamond", 0, is_entry=True),
        "A": BasicBlock("A", "cfg_diamond", 1),
        "B": BasicBlock("B", "cfg_diamond", 2),
        "C": BasicBlock("C", "cfg_diamond", 3),
        "D": BasicBlock("D", "cfg_diamond", 4),
        "EXIT": BasicBlock("EXIT", "cfg_diamond", 5, is_exit=True),
    }
    cfg.edges = [
        ControlFlowEdge("e1", "cfg_diamond", "ENTRY", "A"),
        ControlFlowEdge("e2", "cfg_diamond", "A", "B"),
        ControlFlowEdge("e3", "cfg_diamond", "A", "C"),
        ControlFlowEdge("e4", "cfg_diamond", "B", "D"),
        ControlFlowEdge("e5", "cfg_diamond", "C", "D"),
        ControlFlowEdge("e6", "cfg_diamond", "D", "EXIT"),
    ]

    analyzer = DominatorAnalyzer()
    pdom = analyzer.compute_post_dominators(cfg)
    ipdom = analyzer.compute_immediate_post_dominators(pdom, "EXIT")

    assert "D" in pdom["A"]
    assert "EXIT" in pdom["A"]
    assert ipdom["A"] == "D"
