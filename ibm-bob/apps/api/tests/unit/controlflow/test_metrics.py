"""Unit tests for MetricsCalculator in Phase 5 Control Flow Intelligence Engine."""

import pytest
from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge, ControlFlowGraph
from app.analysis.controlflow.metrics import MetricsCalculator


def test_metrics_calculator_cyclomatic_complexity() -> None:
    """Test M = E - N + 2 formula and risk categorization."""
    cfg = ControlFlowGraph(
        cfg_id="cfg_metrics",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="metrics",
        entry_block_id="ENTRY",
        exit_block_id="EXIT",
    )
    # N = 4 blocks, E = 4 edges => M = 4 - 4 + 2 = 2
    cfg.blocks = {
        "ENTRY": BasicBlock("ENTRY", "cfg_metrics", 0, is_entry=True),
        "A": BasicBlock("A", "cfg_metrics", 1),
        "B": BasicBlock("B", "cfg_metrics", 2),
        "EXIT": BasicBlock("EXIT", "cfg_metrics", 3, is_exit=True),
    }
    cfg.edges = [
        ControlFlowEdge("e1", "cfg_metrics", "ENTRY", "A"),
        ControlFlowEdge("e2", "cfg_metrics", "A", "B"),
        ControlFlowEdge("e3", "cfg_metrics", "A", "EXIT"),
        ControlFlowEdge("e4", "cfg_metrics", "B", "EXIT"),
    ]

    calc = MetricsCalculator()
    metric = calc.calculate_metrics(cfg)

    assert metric.total_basic_blocks == 4
    assert metric.total_edges == 4
    assert metric.cyclomatic_complexity == 2
    assert metric.risk_level == "LOW"
