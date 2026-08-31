"""Unit tests for PathAnalyzer in Phase 5 Control Flow Intelligence Engine."""

import pytest
from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge, ControlFlowGraph
from app.analysis.controlflow.path_analyzer import PathAnalyzer


def test_path_analyzer_find_paths() -> None:
    """Test bounded path enumeration and reachability."""
    cfg = ControlFlowGraph(
        cfg_id="cfg_paths",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="paths",
        entry_block_id="ENTRY",
        exit_block_id="EXIT",
    )
    cfg.blocks = {
        "ENTRY": BasicBlock("ENTRY", "cfg_paths", 0, is_entry=True),
        "A": BasicBlock("A", "cfg_paths", 1),
        "B": BasicBlock("B", "cfg_paths", 2),
        "EXIT": BasicBlock("EXIT", "cfg_paths", 3, is_exit=True),
    }
    cfg.edges = [
        ControlFlowEdge("e1", "cfg_paths", "ENTRY", "A"),
        ControlFlowEdge("e2", "cfg_paths", "ENTRY", "B"),
        ControlFlowEdge("e3", "cfg_paths", "A", "EXIT"),
        ControlFlowEdge("e4", "cfg_paths", "B", "EXIT"),
    ]

    analyzer = PathAnalyzer()
    assert analyzer.is_reachable(cfg, "ENTRY", "EXIT") is True
    assert analyzer.is_reachable(cfg, "A", "B") is False

    paths = analyzer.find_all_paths(cfg, "ENTRY", "EXIT")
    assert len(paths) == 2
    assert ["ENTRY", "A", "EXIT"] in paths
    assert ["ENTRY", "B", "EXIT"] in paths
