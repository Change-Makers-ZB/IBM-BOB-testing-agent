"""Cyclomatic Complexity Metrics calculator and risk level categorizer."""

from __future__ import annotations

from app.analysis.controlflow.cfg_model import CFGMetric, ControlFlowGraph


class MetricsCalculator:
    """Calculates Cyclomatic Complexity (M = E - N + 2P) and CFG metrics."""

    def calculate_metrics(self, cfg: ControlFlowGraph) -> CFGMetric:
        """Compute E - N + 2 complexity and populate metrics."""
        n_blocks = len(cfg.blocks)
        n_edges = len(cfg.edges)
        n_branches = len(cfg.branches)
        n_loops = len(cfg.loops)

        # M = E - N + 2 (assuming 1 connected component per CFG)
        complexity = max(1, n_edges - n_blocks + 2)

        # Risk categorization
        if complexity <= 5:
            risk = "LOW"
        elif complexity <= 10:
            risk = "MEDIUM"
        elif complexity <= 20:
            risk = "HIGH"
        else:
            risk = "VERY_HIGH"

        unreachable_cnt = sum(1 for b in cfg.blocks.values() if b.block_type == "UNREACHABLE")

        metric = CFGMetric(
            total_basic_blocks=n_blocks,
            total_edges=n_edges,
            total_branches=n_branches,
            total_loops=n_loops,
            cyclomatic_complexity=complexity,
            risk_level=risk,
            unreachable_blocks=unreachable_cnt,
        )

        cfg.metrics = metric
        return metric
