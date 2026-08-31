"""
Knowledge Graph Validator for Unified Code Knowledge Graph.

Validates node/edge consistency, scan isolation, orphan relationships, and computes
Graph Integrity metrics.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Set

from app.models.knowledge_graph import (
    KnowledgeGraphDiagnostic,
    KnowledgeGraphEdge,
    KnowledgeGraphNode,
)


@dataclass
class ValidationResult:
    """Graph integrity and validation summary metrics."""

    scan_id: str
    is_valid: bool = True
    node_count: int = 0
    edge_count: int = 0
    orphan_count: int = 0
    duplicate_count: int = 0
    invalid_edges_count: int = 0
    provenance_completeness: float = 100.0
    resolution_rate: float = 100.0
    nodes_by_type: Dict[str, int] = field(default_factory=dict)
    edges_by_type: Dict[str, int] = field(default_factory=dict)
    diagnostics: List[KnowledgeGraphDiagnostic] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scan_id": self.scan_id,
            "is_valid": self.is_valid,
            "node_count": self.node_count,
            "edge_count": self.edge_count,
            "orphan_count": self.orphan_count,
            "duplicate_count": self.duplicate_count,
            "invalid_edges_count": self.invalid_edges_count,
            "provenance_completeness": self.provenance_completeness,
            "resolution_rate": self.resolution_rate,
            "nodes_by_type": self.nodes_by_type,
            "edges_by_type": self.edges_by_type,
            "diagnostic_count": len(self.diagnostics),
        }


class KnowledgeGraphValidator:
    """Validates structural consistency and scan isolation for a Knowledge Graph."""

    def __init__(
        self,
        scan_id: str,
        nodes: Dict[str, KnowledgeGraphNode],
        edges: Dict[str, KnowledgeGraphEdge],
    ) -> None:
        self.scan_id = scan_id
        self.nodes = nodes
        self.edges = edges

    def validate(self) -> ValidationResult:
        result = ValidationResult(scan_id=self.scan_id)
        result.node_count = len(self.nodes)
        result.edge_count = len(self.edges)

        connected_node_ids: Set[str] = set()
        resolved_edge_count = 0
        prov_node_count = 0

        # Count Nodes by Type & Provenance
        for node in self.nodes.values():
            result.nodes_by_type[node.node_type] = result.nodes_by_type.get(node.node_type, 0) + 1
            if node.phase_origin:
                prov_node_count += 1

            if node.scan_id != self.scan_id:
                result.is_valid = False
                result.diagnostics.append(
                    KnowledgeGraphDiagnostic(
                        id=str(uuid.uuid4()),
                        scan_id=self.scan_id,
                        severity="ERROR",
                        code="CROSS_SCAN_NODE",
                        message=f"Node {node.id} has invalid scan_id {node.scan_id}",
                        entity_ref=node.id,
                    )
                )

        # Validate Edges & Collect Connection Degree
        for edge in self.edges.values():
            result.edges_by_type[edge.edge_type] = result.edges_by_type.get(edge.edge_type, 0) + 1

            if edge.resolution_status in ("EXACT", "RESOLVED"):
                resolved_edge_count += 1

            if edge.source_node_id not in self.nodes:
                result.invalid_edges_count += 1
                result.diagnostics.append(
                    KnowledgeGraphDiagnostic(
                        id=str(uuid.uuid4()),
                        scan_id=self.scan_id,
                        severity="ERROR",
                        code="MISSING_EDGE_SOURCE",
                        message=f"Edge {edge.id} references missing source node {edge.source_node_id}",
                        entity_ref=edge.id,
                    )
                )

            if edge.target_node_id not in self.nodes:
                result.invalid_edges_count += 1
                result.diagnostics.append(
                    KnowledgeGraphDiagnostic(
                        id=str(uuid.uuid4()),
                        scan_id=self.scan_id,
                        severity="ERROR",
                        code="MISSING_EDGE_TARGET",
                        message=f"Edge {edge.id} references missing target node {edge.target_node_id}",
                        entity_ref=edge.id,
                    )
                )

            if edge.source_node_id in self.nodes and edge.target_node_id in self.nodes:
                connected_node_ids.add(edge.source_node_id)
                connected_node_ids.add(edge.target_node_id)

        # Orphan Node Detection (nodes unconnected except REPOSITORY/PROJECT)
        orphan_count = 0
        for node in self.nodes.values():
            if node.node_type not in ("REPOSITORY", "PROJECT") and node.id not in connected_node_ids:
                orphan_count += 1

        result.orphan_count = orphan_count

        # Compute Provenance Completeness & Resolution Rate
        if result.node_count > 0:
            result.provenance_completeness = round((prov_node_count / result.node_count) * 100.0, 2)

        if result.edge_count > 0:
            result.resolution_rate = round((resolved_edge_count / result.edge_count) * 100.0, 2)

        if result.invalid_edges_count > 0:
            result.is_valid = False

        return result
