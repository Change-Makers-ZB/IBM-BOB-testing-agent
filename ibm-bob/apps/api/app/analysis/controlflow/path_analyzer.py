"""Bounded CFG Path Enumerator and Reachability Engine protecting against path explosion."""

from __future__ import annotations

import time
from typing import Any

from app.analysis.controlflow.cfg_model import ControlFlowGraph


class PathAnalyzer:
    """Bounded path traversal and reachability query engine."""

    def is_reachable(self, cfg: ControlFlowGraph, start_block_id: str, target_block_id: str) -> bool:
        """Return True if target_block_id is reachable from start_block_id."""
        if start_block_id == target_block_id:
            return True

        adj: dict[str, list[str]] = {}
        for e in cfg.edges:
            adj.setdefault(e.source_block_id, []).append(e.target_block_id)

        visited = {start_block_id}
        queue = [start_block_id]
        while queue:
            curr = queue.pop(0)
            for nxt in adj.get(curr, []):
                if nxt == target_block_id:
                    return True
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return False

    def find_all_paths(
        self,
        cfg: ControlFlowGraph,
        start_block_id: str,
        target_block_id: str,
        max_depth: int = 50,
        max_paths: int = 100,
        timeout_seconds: float = 2.0,
    ) -> list[list[str]]:
        """Find bounded execution paths between start_block_id and target_block_id."""
        adj: dict[str, list[str]] = {}
        for e in cfg.edges:
            adj.setdefault(e.source_block_id, []).append(e.target_block_id)

        paths: list[list[str]] = []
        start_time = time.perf_counter()

        def dfs(curr: str, current_path: list[str], visited_set: set[str]) -> None:
            if len(paths) >= max_paths:
                return
            if (time.perf_counter() - start_time) > timeout_seconds:
                return
            if len(current_path) > max_depth:
                return

            if curr == target_block_id:
                paths.append(list(current_path))
                return

            for nxt in adj.get(curr, []):
                if nxt not in visited_set:
                    visited_set.add(nxt)
                    current_path.append(nxt)

                    dfs(nxt, current_path, visited_set)

                    current_path.pop()
                    visited_set.remove(nxt)

        dfs(start_block_id, [start_block_id], {start_block_id})
        return paths

    def count_paths(
        self,
        cfg: ControlFlowGraph,
        start_block_id: str,
        target_block_id: str,
        max_depth: int = 50,
        max_paths: int = 500,
    ) -> int:
        """Count total bounded execution paths between start and target."""
        paths = self.find_all_paths(
            cfg, start_block_id, target_block_id, max_depth=max_depth, max_paths=max_paths, timeout_seconds=1.0
        )
        return len(paths)
