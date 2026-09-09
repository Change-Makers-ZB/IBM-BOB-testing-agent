"""
Performance Benchmark Test for Phase 6 Data Flow Intelligence Engine.
Measures fixpoint solver throughput and reaching definitions / live variables calculation
over 10,000+ basic blocks and definitions.
"""

import time

from app.analysis.controlflow.cfg_model import BasicBlock, ControlFlowEdge
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import DataDefinition, DataUse
from app.analysis.dataflow.live_variables import LiveVariablesAnalyzer
from app.analysis.dataflow.reaching_definitions import ReachingDefinitionsAnalyzer


def test_data_flow_fixpoint_benchmark_10k_blocks():
    """Benchmark reaching definitions and live variables fixpoint analysis over 10,000 blocks."""
    num_blocks = 10000
    cfg = InMemCFG(
        cfg_id="cfg_bench_10k",
        scan_id="scan_bench",
        file_id="bench.py",
        symbol_id="sym_bench",
        name="bench_func",
        entry_block_id="b_0",
        exit_block_id=f"b_{num_blocks - 1}",
    )

    blocks = {}
    edges = []
    defs = []
    uses = []

    for i in range(num_blocks):
        b_id = f"b_{i}"
        blocks[b_id] = BasicBlock(
            block_id=b_id,
            cfg_id=cfg.cfg_id,
            sequence_number=i,
            block_type="NORMAL" if i < num_blocks - 1 else "RETURN",
            start_line=i + 1,
        )
        if i > 0:
            edges.append(
                ControlFlowEdge(
                    edge_id=f"e_{i}",
                    cfg_id=cfg.cfg_id,
                    source_block_id=f"b_{i - 1}",
                    target_block_id=b_id,
                )
            )

        # Generate def and use every 2 blocks
        if i % 2 == 0:
            defs.append(
                DataDefinition(
                    definition_id=f"d_{i}",
                    scan_id=cfg.scan_id,
                    cfg_id=cfg.cfg_id,
                    block_id=b_id,
                    symbol_id=f"sym_var_{i % 50}",
                    symbol_name=f"var_{i % 50}",
                    definition_type="ASSIGNMENT",
                    source_line=i + 1,
                )
            )
        else:
            uses.append(
                DataUse(
                    use_id=f"u_{i}",
                    scan_id=cfg.scan_id,
                    cfg_id=cfg.cfg_id,
                    block_id=b_id,
                    symbol_id=f"sym_var_{(i - 1) % 50}",
                    symbol_name=f"var_{(i - 1) % 50}",
                    use_type="READ",
                    source_line=i + 1,
                )
            )

    cfg.blocks = blocks
    cfg.edges = edges

    # 1. Benchmark Reaching Definitions
    t0 = time.perf_counter()
    reaching_analyzer = ReachingDefinitionsAnalyzer()
    in_reach, out_reach, chains = reaching_analyzer.analyze(cfg, defs, uses)
    t_reaching = (time.perf_counter() - t0) * 1000

    # 2. Benchmark Live Variables
    t1 = time.perf_counter()
    live_analyzer = LiveVariablesAnalyzer()
    live_in, live_out, lifetimes = live_analyzer.analyze(cfg, defs, uses)
    t_live = (time.perf_counter() - t1) * 1000

    print("\n[DataFlow Benchmark] 10,000 Blocks Fixpoint Execution:")
    print(f"  * Reaching Definitions: {t_reaching:.2f} ms ({len(chains)} def-use chains)")
    print(f"  * Live Variables: {t_live:.2f} ms ({len(lifetimes)} symbol lifetimes)")

    assert len(in_reach) == num_blocks
    assert len(live_in) == num_blocks
    # Performance assertion: Fixpoint solver for 10k blocks should complete well within 5000ms
    assert t_reaching < 5000.0
    assert t_live < 5000.0
