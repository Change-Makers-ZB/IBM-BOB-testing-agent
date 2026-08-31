"""Natural loop analyzer detecting headers, body blocks, back-edges, and nesting levels."""

from __future__ import annotations

from app.analysis.controlflow.cfg_model import ControlFlowGraph, Loop
from app.analysis.controlflow.dominators import DominatorAnalyzer
from app.models.cfg import EdgeType


class LoopAnalyzer:
    """Analyzes natural loops and loop structure in Control Flow Graphs."""

    def __init__(self) -> None:
        self.dom_analyzer = DominatorAnalyzer()

    def analyze_loops(self, cfg: ControlFlowGraph) -> list[Loop]:
        """Detect all natural loops, back-edges, body blocks, and nesting levels."""
        dom_map = self.dom_analyzer.compute_dominators(cfg)
        loops: list[Loop] = []

        # Find back-edges (edge S -> H where H dominates S)
        back_edges: list[tuple[str, str, str]] = []  # (edge_id, S, H)
        for edge in cfg.edges:
            if edge.edge_type in (EdgeType.LOOP_BACK.value, EdgeType.SEQUENTIAL.value, EdgeType.TRUE_BRANCH.value):
                source = edge.source_block_id
                target = edge.target_block_id
                if target in dom_map.get(source, set()):
                    back_edges.append((edge.edge_id, source, target))

        # Group back-edges by header
        loops_by_header: dict[str, list[tuple[str, str]]] = {}
        for edge_id, s, h in back_edges:
            loops_by_header.setdefault(h, []).append((edge_id, s))

        loop_idx = 1
        for header, edges in loops_by_header.items():
            body_set = {header}
            edge_ids = [e[0] for e in edges]

            # Reverse reachability traversal from sources back to header
            for _, source in edges:
                stack = [source]
                while stack:
                    curr = stack.pop()
                    if curr not in body_set:
                        body_set.add(curr)
                        # Add predecessors
                        for e in cfg.edges:
                            if e.target_block_id == curr and e.source_block_id not in body_set:
                                stack.append(e.source_block_id)

            # Exit blocks (successors of body blocks outside loop body)
            exit_blocks: set[str] = set()
            for e in cfg.edges:
                if e.source_block_id in body_set and e.target_block_id not in body_set:
                    exit_blocks.add(e.target_block_id)

            loop_obj = Loop(
                loop_id=f"loop_{cfg.cfg_id[:8]}_{loop_idx}",
                cfg_id=cfg.cfg_id,
                header_block_id=header,
                body_blocks=list(body_set),
                exit_blocks=list(exit_blocks),
                back_edges=edge_ids,
                nesting_level=1,
            )
            loops.append(loop_obj)
            loop_idx += 1

        # Calculate nesting levels
        for l1 in loops:
            for l2 in loops:
                if l1.loop_id != l2.loop_id:
                    # If l1 body is strictly inside l2 body, l1 nesting level increases
                    if set(l1.body_blocks).issubset(set(l2.body_blocks)) and len(l1.body_blocks) < len(l2.body_blocks):
                        l1.nesting_level += 1

        cfg.loops = loops
        cfg.metrics.total_loops = len(loops)
        return loops
