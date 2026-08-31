"""Unit tests for LoopAnalyzer in Phase 5 Control Flow Intelligence Engine."""

import pytest
from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge, ControlFlowGraph
from app.analysis.controlflow.loop_analyzer import LoopAnalyzer
from app.models.cfg import EdgeType


def test_loop_analyzer_single_loop() -> None:
    """Test natural loop detection for loop ENTRY -> HDR -> BODY -> (LOOP_BACK HDR, LOOP_EXIT EXIT)."""
    cfg = ControlFlowGraph(
        cfg_id="cfg_loop",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="loop",
        entry_block_id="ENTRY",
        exit_block_id="EXIT",
    )
    cfg.blocks = {
        "ENTRY": BasicBlock("ENTRY", "cfg_loop", 0, is_entry=True),
        "HDR": BasicBlock("HDR", "cfg_loop", 1, block_type="LOOP_HEADER"),
        "BODY": BasicBlock("BODY", "cfg_loop", 2, block_type="LOOP_BODY"),
        "EXIT": BasicBlock("EXIT", "cfg_loop", 3, is_exit=True),
    }
    cfg.edges = [
        ControlFlowEdge("e1", "cfg_loop", "ENTRY", "HDR"),
        ControlFlowEdge("e2", "cfg_loop", "HDR", "BODY", edge_type=EdgeType.TRUE_BRANCH.value),
        ControlFlowEdge("e3", "cfg_loop", "BODY", "HDR", edge_type=EdgeType.LOOP_BACK.value),
        ControlFlowEdge("e4", "cfg_loop", "HDR", "EXIT", edge_type=EdgeType.LOOP_EXIT.value),
    ]

    analyzer = LoopAnalyzer()
    loops = analyzer.analyze_loops(cfg)

    assert len(loops) == 1
    assert loops[0].header_block_id == "HDR"
    assert "BODY" in loops[0].body_blocks
    assert "EXIT" in loops[0].exit_blocks
