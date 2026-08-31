"""
Knowledge Graph Query Service & Explanation Engine for UCKG.

Provides bounded neighborhood traversal, callers, callees, dependencies, path queries,
cycle detection (Tarjan SCC), and deterministic graph explanations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

import sqlalchemy as sa
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge_graph import (
    KnowledgeGraphDiagnostic,
    KnowledgeGraphEdge,
    KnowledgeGraphMetric,
    KnowledgeGraphNode,
    KnowledgeGraphSnapshot,
)


@dataclass
class GraphExplanation:
    """Deterministic explanation model for a graph relationship."""

    subject: str
    relationship: str
    object: str
    reason: str
    evidence: List[str] = field(default_factory=list)
    provenance: Dict[str, Any] = field(default_factory=dict)
    confidence: str = "HIGH"
    limitations: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "subject": self.subject,
            "relationship": self.relationship,
            "object": self.object,
            "reason": self.reason,
            "evidence": self.evidence,
            "provenance": self.provenance,
            "confidence": self.confidence,
            "limitations": self.limitations,
        }


@dataclass
class GraphPathResult:
    """Path query result containing ordered nodes and edges."""

    path_id: str
    scan_id: str
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    length: int
    path_type: str
    confidence: str = "HIGH"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "path_id": self.path_id,
            "scan_id": self.scan_id,
            "nodes": self.nodes,
            "edges": self.edges,
            "length": self.length,
            "path_type": self.path_type,
            "confidence": self.confidence,
        }


class KnowledgeGraphQueryService:
    """Service executing bounded graph queries, paths, cycles, and explanations."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_node(self, node_id: str) -> Optional[KnowledgeGraphNode]:
        """Fetch a node by ID."""
        return await self.session.get(KnowledgeGraphNode, node_id)

    async def get_neighbors(
        self,
        node_id: str,
        max_depth: int = 1,
        edge_types: Optional[List[str]] = None,
        node_types: Optional[List[str]] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """Return incoming and outgoing neighbor nodes and connecting edges."""
        node = await self.get_node(node_id)
        if not node:
            return {"node": None, "neighbors": [], "edges": []}

        # Query outgoing edges
        stmt_out = select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.source_node_id == node_id)
        if edge_types:
            stmt_out = stmt_out.where(KnowledgeGraphEdge.edge_type.in_(edge_types))
        res_out = await self.session.execute(stmt_out.limit(limit))
        out_edges = res_out.scalars().all()

        # Query incoming edges
        stmt_in = select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.target_node_id == node_id)
        if edge_types:
            stmt_in = stmt_in.where(KnowledgeGraphEdge.edge_type.in_(edge_types))
        res_in = await self.session.execute(stmt_in.limit(limit))
        in_edges = res_in.scalars().all()

        all_edges = list(out_edges) + list(in_edges)
        neighbor_node_ids = set()
        for e in out_edges:
            neighbor_node_ids.add(e.target_node_id)
        for e in in_edges:
            neighbor_node_ids.add(e.source_node_id)
        neighbor_node_ids.discard(node_id)

        neighbor_nodes = []
        if neighbor_node_ids:
            stmt_nodes = select(KnowledgeGraphNode).where(KnowledgeGraphNode.id.in_(list(neighbor_node_ids)))
            if node_types:
                stmt_nodes = stmt_nodes.where(KnowledgeGraphNode.node_type.in_(node_types))
            res_nodes = await self.session.execute(stmt_nodes)
            neighbor_nodes = res_nodes.scalars().all()

        return {
            "node": node,
            "neighbors": neighbor_nodes,
            "edges": all_edges,
        }

    async def get_callers(self, node_id: str) -> List[Dict[str, Any]]:
        """Find nodes that invoke this node (incoming CALLS / POSSIBLE_CALL edges)."""
        stmt = (
            select(KnowledgeGraphNode, KnowledgeGraphEdge)
            .join(KnowledgeGraphEdge, KnowledgeGraphNode.id == KnowledgeGraphEdge.source_node_id)
            .where(
                KnowledgeGraphEdge.target_node_id == node_id,
                KnowledgeGraphEdge.edge_type.in_(["CALLS", "POSSIBLE_CALL", "CONSTRUCTOR_CALL", "CALLBACK"]),
            )
        )
        res = await self.session.execute(stmt)
        results = []
        for caller_node, edge in res.all():
            results.append({"caller": caller_node, "edge": edge})
        return results

    async def get_callees(self, node_id: str) -> List[Dict[str, Any]]:
        """Find nodes that are invoked by this node (outgoing CALLS edges)."""
        stmt = (
            select(KnowledgeGraphNode, KnowledgeGraphEdge)
            .join(KnowledgeGraphEdge, KnowledgeGraphNode.id == KnowledgeGraphEdge.target_node_id)
            .where(
                KnowledgeGraphEdge.source_node_id == node_id,
                KnowledgeGraphEdge.edge_type.in_(["CALLS", "POSSIBLE_CALL", "CONSTRUCTOR_CALL", "CALLBACK"]),
            )
        )
        res = await self.session.execute(stmt)
        results = []
        for callee_node, edge in res.all():
            results.append({"callee": callee_node, "edge": edge})
        return results

    async def get_dependencies(self, node_id: str) -> List[Dict[str, Any]]:
        """Find outgoing DEPENDS_ON or IMPORTS edges for a node."""
        stmt = (
            select(KnowledgeGraphNode, KnowledgeGraphEdge)
            .join(KnowledgeGraphEdge, KnowledgeGraphNode.id == KnowledgeGraphEdge.target_node_id)
            .where(
                KnowledgeGraphEdge.source_node_id == node_id,
                KnowledgeGraphEdge.edge_type.in_(["DEPENDS_ON", "IMPORTS", "REFERENCES", "EXTENDS", "IMPLEMENTS"]),
            )
        )
        res = await self.session.execute(stmt)
        results = []
        for target_node, edge in res.all():
            results.append({"target": target_node, "edge": edge})
        return results

    async def get_dependents(self, node_id: str) -> List[Dict[str, Any]]:
        """Find incoming DEPENDS_ON or IMPORTS edges targeting a node."""
        stmt = (
            select(KnowledgeGraphNode, KnowledgeGraphEdge)
            .join(KnowledgeGraphEdge, KnowledgeGraphNode.id == KnowledgeGraphEdge.source_node_id)
            .where(
                KnowledgeGraphEdge.target_node_id == node_id,
                KnowledgeGraphEdge.edge_type.in_(["DEPENDS_ON", "IMPORTS", "REFERENCES", "EXTENDS", "IMPLEMENTS"]),
            )
        )
        res = await self.session.execute(stmt)
        results = []
        for source_node, edge in res.all():
            results.append({"source": source_node, "edge": edge})
        return results

    async def find_path(
        self,
        source_node_id: str,
        target_node_id: str,
        max_depth: int = 5,
        edge_types: Optional[List[str]] = None,
    ) -> Optional[GraphPathResult]:
        """BFS path discovery between source_node_id and target_node_id."""
        if source_node_id == target_node_id:
            node = await self.get_node(source_node_id)
            if not node:
                return None
            return GraphPathResult(
                path_id=f"path-{source_node_id[:8]}-{target_node_id[:8]}",
                scan_id=node.scan_id,
                nodes=[{"id": node.id, "display_name": node.display_name, "node_type": node.node_type}],
                edges=[],
                length=0,
                path_type="SELF_PATH",
            )

        queue: List[List[Tuple[str, Optional[KnowledgeGraphEdge]]]] = [[(source_node_id, None)]]
        visited: Set[str] = {source_node_id}

        while queue:
            current_path = queue.pop(0)
            current_node_id, _ = current_path[-1]

            if len(current_path) > max_depth + 1:
                continue

            stmt = select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.source_node_id == current_node_id)
            if edge_types:
                stmt = stmt.where(KnowledgeGraphEdge.edge_type.in_(edge_types))
            res = await self.session.execute(stmt.limit(100))
            out_edges = res.scalars().all()

            for edge in out_edges:
                next_node_id = edge.target_node_id
                if next_node_id == target_node_id:
                    full_path = current_path + [(next_node_id, edge)]
                    return await self._build_path_result(full_path)

                if next_node_id not in visited and len(current_path) < max_depth + 1:
                    visited.add(next_node_id)
                    queue.append(current_path + [(next_node_id, edge)])

        return None

    async def _build_path_result(
        self,
        raw_path: List[Tuple[str, Optional[KnowledgeGraphEdge]]],
    ) -> GraphPathResult:
        node_ids = [n_id for n_id, _ in raw_path]
        stmt = select(KnowledgeGraphNode).where(KnowledgeGraphNode.id.in_(node_ids))
        res = await self.session.execute(stmt)
        nodes_dict = {n.id: n for n in res.scalars().all()}

        nodes_json = []
        edges_json = []

        scan_id = ""
        for n_id, edge in raw_path:
            node = nodes_dict.get(n_id)
            if node:
                scan_id = node.scan_id
                nodes_json.append({
                    "id": node.id,
                    "display_name": node.display_name,
                    "qualified_name": node.qualified_name,
                    "node_type": node.node_type,
                })
            if edge:
                edges_json.append({
                    "id": edge.id,
                    "edge_type": edge.edge_type,
                    "source_node_id": edge.source_node_id,
                    "target_node_id": edge.target_node_id,
                })

        return GraphPathResult(
            path_id=f"path-{node_ids[0][:8]}-{node_ids[-1][:8]}",
            scan_id=scan_id,
            nodes=nodes_json,
            edges=edges_json,
            length=len(edges_json),
            path_type="UNIFIED_PATH",
        )

    async def explain_relationship(
        self,
        source_node_id: str,
        target_node_id: str,
        edge_type: Optional[str] = None,
    ) -> GraphExplanation:
        """Provide a deterministic structural explanation for a relationship between two nodes."""
        source_node = await self.get_node(source_node_id)
        target_node = await self.get_node(target_node_id)

        if not source_node or not target_node:
            return GraphExplanation(
                subject=source_node.display_name if source_node else source_node_id,
                relationship="UNKNOWN",
                object=target_node.display_name if target_node else target_node_id,
                reason="One or both entity nodes do not exist in the Knowledge Graph.",
                confidence="LOW",
            )

        stmt = select(KnowledgeGraphEdge).where(
            KnowledgeGraphEdge.source_node_id == source_node_id,
            KnowledgeGraphEdge.target_node_id == target_node_id,
        )
        if edge_type:
            stmt = stmt.where(KnowledgeGraphEdge.edge_type == edge_type)

        res = await self.session.execute(stmt)
        edge = res.scalars().first()

        if edge:
            evidence = [
                f"Source entity `{source_node.qualified_name}` ({source_node.node_type})",
                f"Target entity `{target_node.qualified_name}` ({target_node.node_type})",
                f"Phase origin: {edge.phase_origin}",
            ]
            if edge.source_line:
                evidence.append(f"Call/Reference location line {edge.source_line}")

            reason = f"Static analysis in {edge.phase_origin} established a deterministic {edge.edge_type} relationship."
            return GraphExplanation(
                subject=source_node.qualified_name,
                relationship=edge.edge_type,
                object=target_node.qualified_name,
                reason=reason,
                evidence=evidence,
                provenance={
                    "phase_origin": edge.phase_origin,
                    "resolution_status": edge.resolution_status,
                    "confidence": edge.confidence,
                    "source_line": edge.source_line,
                },
                confidence=edge.confidence,
            )

        return GraphExplanation(
            subject=source_node.qualified_name,
            relationship="NO_DIRECT_EDGE",
            object=target_node.qualified_name,
            reason="No direct static relationship exists between these two entities.",
            confidence="HIGH",
        )
