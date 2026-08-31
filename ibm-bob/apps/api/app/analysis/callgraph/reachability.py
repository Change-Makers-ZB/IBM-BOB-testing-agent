"""ReachabilityAnalyzer — performs bounded call graph path searches and reachability queries."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Any

from app.models.call_edge import CallEdge


@dataclass
class CallPathResult:
    source_symbol_id: str
    target_symbol_id: str
    path: list[str]
    length: int
    edges: list[dict[str, Any]]


class ReachabilityAnalyzer:
    """Bounded graph reachability and path search engine."""

    def __init__(self, edges: list[CallEdge]) -> None:
        self.edges = edges
        self.adj_out: dict[str, list[CallEdge]] = defaultdict(list)
        self.adj_in: dict[str, list[CallEdge]] = defaultdict(list)

        for edge in edges:
            self.adj_out[edge.caller_symbol_id].append(edge)
            self.adj_in[edge.callee_symbol_id].append(edge)

    def find_direct_callers(self, symbol_id: str) -> list[str]:
        """Find direct caller symbol IDs."""
        return list({e.caller_symbol_id for e in self.adj_in.get(symbol_id, [])})

    def find_direct_callees(self, symbol_id: str) -> list[str]:
        """Find direct callee symbol IDs."""
        return list({e.callee_symbol_id for e in self.adj_out.get(symbol_id, [])})

    def find_transitive_callers(self, symbol_id: str, max_depth: int = 5) -> list[str]:
        """Find all transitive caller symbol IDs up to max_depth."""
        visited: set[str] = set()
        queue: deque[tuple[str, int]] = deque([(symbol_id, 0)])

        while queue:
            curr, depth = queue.popleft()
            if depth >= max_depth:
                continue

            for edge in self.adj_in.get(curr, []):
                caller = edge.caller_symbol_id
                if caller not in visited and caller != symbol_id:
                    visited.add(caller)
                    queue.append((caller, depth + 1))

        return list(visited)

    def find_transitive_callees(self, symbol_id: str, max_depth: int = 5) -> list[str]:
        """Find all transitive callee symbol IDs up to max_depth."""
        visited: set[str] = set()
        queue: deque[tuple[str, int]] = deque([(symbol_id, 0)])

        while queue:
            curr, depth = queue.popleft()
            if depth >= max_depth:
                continue

            for edge in self.adj_out.get(curr, []):
                callee = edge.callee_symbol_id
                if callee not in visited and callee != symbol_id:
                    visited.add(callee)
                    queue.append((callee, depth + 1))

        return list(visited)

    def find_shortest_path(
        self, source_id: str, target_id: str, max_depth: int = 10
    ) -> CallPathResult | None:
        """Find the shortest call path between source and target symbols via BFS."""
        if source_id == target_id:
            return CallPathResult(
                source_symbol_id=source_id,
                target_symbol_id=target_id,
                path=[source_id],
                length=0,
                edges=[],
            )

        queue: deque[tuple[str, list[str], list[CallEdge]]] = deque(
            [(source_id, [source_id], [])]
        )
        visited = {source_id}

        while queue:
            curr, path, edge_path = queue.popleft()
            if len(path) > max_depth:
                continue

            for edge in self.adj_out.get(curr, []):
                nxt = edge.callee_symbol_id
                if nxt == target_id:
                    final_path = path + [nxt]
                    final_edges = edge_path + [edge]
                    return CallPathResult(
                        source_symbol_id=source_id,
                        target_symbol_id=target_id,
                        path=final_path,
                        length=len(final_edges),
                        edges=[
                            {
                                "id": e.id,
                                "caller": e.caller_symbol_id,
                                "callee": e.callee_symbol_id,
                                "edge_type": e.edge_type,
                            }
                            for e in final_edges
                        ],
                    )

                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [nxt], edge_path + [edge]))

        return None
