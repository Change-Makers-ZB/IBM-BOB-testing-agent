"""Unit tests for DefUseExtractor in Phase 6 Data Flow Engine."""

from app.analysis.controlflow.cfg_model import BasicBlock
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.def_use_extractor import DefUseExtractor


def test_def_use_extractor_synthetic():
    cfg = InMemCFG(
        cfg_id="cfg_1",
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="test_fn",
        entry_block_id="b0",
        exit_block_id="b2",
    )
    b0 = BasicBlock(block_id="b0", cfg_id="cfg_1", sequence_number=0, block_type="ENTRY")
    b1 = BasicBlock(block_id="b1", cfg_id="cfg_1", sequence_number=1, block_type="NORMAL")
    b2 = BasicBlock(block_id="b2", cfg_id="cfg_1", sequence_number=2, block_type="RETURN")

    cfg.blocks = {"b0": b0, "b1": b1, "b2": b2}

    extractor = DefUseExtractor()
    defs, uses = extractor.extract_def_use(cfg)

    assert len(defs) >= 2
    assert len(uses) >= 2

    def_types = {d.definition_type for d in defs}
    assert "PARAMETER" in def_types or "ASSIGNMENT" in def_types

    use_types = {u.use_type for u in uses}
    assert "READ" in use_types or "RETURN" in use_types
