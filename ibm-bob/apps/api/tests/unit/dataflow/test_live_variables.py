"""Unit tests for Live Variables Analysis in Phase 6 Data Flow Engine."""

from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import DataDefinition, DataUse
from app.analysis.dataflow.live_variables import LiveVariablesAnalyzer


def test_live_variables_analysis():
    cfg = InMemCFG(
        cfg_id="cfg_live",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="live_fn",
        entry_block_id="b0",
        exit_block_id="b2",
    )
    b0 = BasicBlock(block_id="b0", cfg_id="cfg_live", sequence_number=0, block_type="ENTRY")
    b1 = BasicBlock(block_id="b1", cfg_id="cfg_live", sequence_number=1, block_type="NORMAL")
    b2 = BasicBlock(block_id="b2", cfg_id="cfg_live", sequence_number=2, block_type="RETURN")

    cfg.blocks = {"b0": b0, "b1": b1, "b2": b2}
    cfg.edges = [
        ControlFlowEdge(edge_id="e1", cfg_id="cfg_live", source_block_id="b0", target_block_id="b1"),
        ControlFlowEdge(edge_id="e2", cfg_id="cfg_live", source_block_id="b1", target_block_id="b2"),
    ]

    defs = [
        DataDefinition(definition_id="d1", scan_id="scan_1", cfg_id="cfg_live", block_id="b0", symbol_id="y", symbol_name="y"),
    ]
    uses = [
        DataUse(use_id="u1", scan_id="scan_1", cfg_id="cfg_live", block_id="b2", symbol_id="y", symbol_name="y"),
    ]

    analyzer = LiveVariablesAnalyzer()
    live_in, live_out, lifetimes = analyzer.analyze(cfg, defs, uses)

    assert "y" in live_in["b1"] or "y" in live_out["b1"]
    assert len(lifetimes) == 1
    assert lifetimes[0].symbol_id == "y"
