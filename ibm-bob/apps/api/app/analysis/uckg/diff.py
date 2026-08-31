"""
Knowledge Graph Diff Engine for Unified Code Knowledge Graph.

Compares Knowledge Graph snapshots between Scan A and Scan B to identify added,
removed, and modified nodes and relationships.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Set

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge_graph import KnowledgeGraphEdge, KnowledgeGraphNode


@dataclass
class GraphDiffResult:
    """Diff summary result comparing Scan A vs Scan B."""

    scan_id_a: str
    scan_id_b: str
    added_nodes_count: int = 0
    removed_nodes_count: int = 0
    modified_nodes_count: int = 0
    added_edges_count: int = 0
    removed_edges_count: int = 0
    change_categories: List[str] = field(default_factory=list)
    added_nodes: List[Dict[str, Any]] = field(default_factory=list)
    removed_nodes: List[Dict[str, Any]] = field(default_factory=list)
    added_edges: List[Dict[str, Any]] = field(default_factory=list)
    removed_edges: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scan_id_a": self.scan_id_a,
            "scan_id_b": self.scan_id_b,
            "added_nodes_count": self.added_nodes_count,
            "removed_nodes_count": self.removed_nodes_count,
            "modified_nodes_count": self.modified_nodes_count,
            "added_edges_count": self.added_edges_count,
            "removed_edges_count": self.removed_edges_count,
            "change_categories": self.change_categories,
            "added_nodes": self.added_nodes,
            "removed_nodes": self.removed_nodes,
            "added_edges": self.added_edges,
            "removed_edges": self.removed_edges,
        }


class KnowledgeGraphDiffEngine:
    """Computes structural diffs between two Knowledge Graph scans."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def compare(self, scan_id_a: str, scan_id_b: str) -> GraphDiffResult:
        """Compare Scan A and Scan B."""
        result = GraphDiffResult(scan_id_a=scan_id_a, scan_id_b=scan_id_b)

        # Load Scan A Nodes
        stmt_a = select(KnowledgeGraphNode).where(KnowledgeGraphNode.scan_id == scan_id_a)
        res_a = await self.session.execute(stmt_a)
        nodes_a = {n.canonical_key: n for n in res_a.scalars().all()}

        # Load Scan B Nodes
        stmt_b = select(KnowledgeGraphNode).where(KnowledgeGraphNode.scan_id == scan_id_b)
        res_b = await self.session.execute(stmt_b)
        nodes_b = {n.canonical_key: n for n in res_b.scalars().all()}

        keys_a = set(nodes_a.keys())
        keys_b = set(nodes_b.keys())

        added_keys = keys_b - keys_a
        removed_keys = keys_a - keys_b
        common_keys = keys_a & keys_b

        for k in added_keys:
            n = nodes_b[k]
            result.added_nodes.append({
                "canonical_key": k,
                "display_name": n.display_name,
                "node_type": n.node_type,
            })

        for k in removed_keys:
            n = nodes_a[k]
            result.removed_nodes.append({
                "canonical_key": k,
                "display_name": n.display_name,
                "node_type": n.node_type,
            })

        modified_count = 0
        for k in common_keys:
            n_a = nodes_a[k]
            n_b = nodes_b[k]
            if n_a.start_line != n_b.start_line or n_a.node_type != n_b.node_type:
                modified_count += 1

        result.added_nodes_count = len(added_keys)
        result.removed_nodes_count = len(removed_keys)
        result.modified_nodes_count = modified_count

        # Load Scan A Edges
        stmt_e_a = select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.scan_id == scan_id_a)
        res_e_a = await self.session.execute(stmt_e_a)
        edges_a = {f"{e.source_node_id}::{e.edge_type}::{e.target_node_id}": e for e in res_e_a.scalars().all()}

        # Load Scan B Edges
        stmt_e_b = select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.scan_id == scan_id_b)
        res_e_b = await self.session.execute(stmt_e_b)
        edges_b = {f"{e.source_node_id}::{e.edge_type}::{e.target_node_id}": e for e in res_e_b.scalars().all()}

        e_keys_a = set(edges_a.keys())
        e_keys_b = set(edges_b.keys())

        added_edge_keys = e_keys_b - e_keys_a
        removed_edge_keys = e_keys_a - e_keys_b

        for ek in added_edge_keys:
            e = edges_b[ek]
            result.added_edges.append({
                "edge_type": e.edge_type,
                "phase_origin": e.phase_origin,
            })
            if "CALL" in e.edge_type and "CALL_GRAPH_CHANGED" not in result.change_categories:
                result.change_categories.append("CALL_GRAPH_CHANGED")
            if "FLOW" in e.edge_type and "DATA_FLOW_CHANGED" not in result.change_categories:
                result.change_categories.append("DATA_FLOW_CHANGED")

        for ek in removed_edge_keys:
            e = edges_a[ek]
            result.removed_edges.append({
                "edge_type": e.edge_type,
                "phase_origin": e.phase_origin,
            })

        result.added_edges_count = len(added_edge_keys)
        result.removed_edges_count = len(removed_edge_keys)

        return result
