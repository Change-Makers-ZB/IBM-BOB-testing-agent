"""Dominator and Post-Dominator tree calculations for Phase 5 Control Flow Intelligence Engine."""

from __future__ import annotations

from app.analysis.controlflow.cfg_model import ControlFlowGraph


class DominatorAnalyzer:
    """Computes Dominator and Post-Dominator sets, immediate dominators, and dominator trees."""

    def compute_dominators(self, cfg: ControlFlowGraph) -> dict[str, set[str]]:
        """Calculate dominator set for each block B in the CFG."""
        all_blocks = set(cfg.blocks.keys())
        entry = cfg.entry_block_id

        # Predecessors map
        preds: dict[str, set[str]] = {b: set() for b in all_blocks}
        for e in cfg.edges:
            if e.source_block_id in preds and e.target_block_id in preds:
                preds[e.target_block_id].add(e.source_block_id)

        # Iterative Lengauer-Tarjan / fixed-point algorithm
        dom: dict[str, set[str]] = {}
        for b in all_blocks:
            if b == entry:
                dom[b] = {entry}
            else:
                dom[b] = set(all_blocks)

        changed = True
        while changed:
            changed = False
            for b in all_blocks:
                if b == entry:
                    continue
                p_set = preds.get(b, set())
                if not p_set:
                    new_dom = {b}
                else:
                    intersection = set.intersection(*(dom[p] for p in p_set if p in dom))
                    new_dom = {b}.union(intersection)

                if new_dom != dom[b]:
                    dom[b] = new_dom
                    changed = True

        return dom

    def compute_immediate_dominators(
        self, dom: dict[str, set[str]], entry_id: str
    ) -> dict[str, str | None]:
        """Compute immediate dominator (idom) for each block B."""
        idom: dict[str, str | None] = {}
        for b, doms in dom.items():
            if b == entry_id:
                idom[b] = None
                continue
            strict_doms = doms - {b}
            # idom is the unique element in strict_doms that does not dominate any other element in strict_doms
            immed = None
            for d in strict_doms:
                if all(d not in dom[s] for s in strict_doms if s != d):
                    immed = d
                    break
            idom[b] = immed
        return idom

    def compute_post_dominators(self, cfg: ControlFlowGraph) -> dict[str, set[str]]:
        """Calculate post-dominator set for each block B in the CFG."""
        all_blocks = set(cfg.blocks.keys())
        exit_b = cfg.exit_block_id

        # Successors map
        succs: dict[str, set[str]] = {b: set() for b in all_blocks}
        for e in cfg.edges:
            if e.source_block_id in succs and e.target_block_id in succs:
                succs[e.source_block_id].add(e.target_block_id)

        # Reverse fixed-point iteration
        post_dom: dict[str, set[str]] = {}
        for b in all_blocks:
            if b == exit_b:
                post_dom[b] = {exit_b}
            else:
                post_dom[b] = set(all_blocks)

        changed = True
        while changed:
            changed = False
            for b in all_blocks:
                if b == exit_b:
                    continue
                s_set = succs.get(b, set())
                if not s_set:
                    new_post = {b}
                else:
                    intersection = set.intersection(*(post_dom[s] for s in s_set if s in post_dom))
                    new_post = {b}.union(intersection)

                if new_post != post_dom[b]:
                    post_dom[b] = new_post
                    changed = True

        return post_dom

    def compute_immediate_post_dominators(
        self, post_dom: dict[str, set[str]], exit_id: str
    ) -> dict[str, str | None]:
        """Compute immediate post-dominator (ipdom) for each block B."""
        ipdom: dict[str, str | None] = {}
        for b, pdoms in post_dom.items():
            if b == exit_id:
                ipdom[b] = None
                continue
            strict_pdoms = pdoms - {b}
            immed = None
            for p in strict_pdoms:
                if all(p not in post_dom[s] for s in strict_pdoms if s != p):
                    immed = p
                    break
            ipdom[b] = immed
        return ipdom
