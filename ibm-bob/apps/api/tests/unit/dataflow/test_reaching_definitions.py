"""Unit tests for Reaching Definitions Analysis in Phase 6 Data Flow Engine."""

from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import DataDefinition, DataUse
from app.analysis.dataflow.reaching_definitions import ReachingDefinitionsAnalyzer


def test_reaching_definitions_branching():
    cfg = InMemCFG(
        cfg_id="cfg_reach",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="branch_fn",
        entry_block_id="b0",
        exit_block_id="b3",
    )
    b0 = BasicBlock(block_id="b0", cfg_id="cfg_reach", sequence_number=0, block_type="ENTRY")
    b1 = BasicBlock(block_id="b1", cfg_id="cfg_reach", sequence_number=1, block_type="NORMAL")
    b2 = BasicBlock(block_id="b2", cfg_id="cfg_reach", sequence_number=2, block_type="NORMAL")
    b3 = BasicBlock(block_id="b3", cfg_id="cfg_reach", sequence_number=3, block_type="NORMAL")

    cfg.blocks = {"b0": b0, "b1": b1, "b2": b2, "b3": b3}
    cfg.edges = [
        ControlFlowEdge(edge_id="e1", cfg_id="cfg_reach", source_block_id="b0", target_block_id="b1"),
        ControlFlowEdge(edge_id="e2", cfg_id="cfg_reach", source_block_id="b0", target_block_id="b2"),
        ControlFlowEdge(edge_id="e3", cfg_id="cfg_reach", source_block_id="b1", target_block_id="b3"),
        ControlFlowEdge(edge_id="e4", cfg_id="cfg_reach", source_block_id="b2", target_block_id="b3"),
    ]

    defs = [
        DataDefinition(definition_id="d1", scan_id="scan_1", cfg_id="cfg_reach", block_id="b1", symbol_id="x", symbol_name="x"),
        DataDefinition(definition_id="d2", scan_id="scan_1", cfg_id="cfg_reach", block_id="b2", symbol_id="x", symbol_name="x"),
    ]
    uses = [
        DataUse(use_id="u1", scan_id="scan_1", cfg_id="cfg_reach", block_id="b3", symbol_id="x", symbol_name="x"),
    ]

    analyzer = ReachingDefinitionsAnalyzer()
    in_reach, out_reach, chains = analyzer.analyze(cfg, defs, uses)

    assert "d1" in in_reach["b3"]
    assert "d2" in in_reach["b3"]
    assert len(chains) == 2
