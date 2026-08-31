"""
Knowledge Graph Impact Analyzer for Unified Code Knowledge Graph.

Calculates direct and transitive impact analysis when a symbol, function, or file
is modified.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Set

import sqlalchemy as sa
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge_graph import KnowledgeGraphEdge, KnowledgeGraphNode


@dataclass
class ImpactAnalysisResult:
    """Result summary for change impact analysis."""

    scan_id: str
    target_node_id: str
    target_node_name: str
    target_node_type: str
    target_file_path: Optional[str]
    direct_callers_count: int = 0
    transitive_callers_count: int = 0
    dependent_files_count: int = 0
    dependent_modules_count: int = 0
    affected_tests_count: int = 0
    impact_level: str = "LOW"  # HIGH, MEDIUM, LOW
    direct_callers: List[Dict[str, Any]] = field(default_factory=list)
    transitive_callers: List[Dict[str, Any]] = field(default_factory=list)
    affected_files: List[str] = field(default_factory=list)
    affected_modules: List[str] = field(default_factory=list)
    affected_tests: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scan_id": self.scan_id,
            "target_node_id": self.target_node_id,
            "target_node_name": self.target_node_name,
            "target_node_type": self.target_node_type,
            "target_file_path": self.target_file_path,
            "direct_callers_count": self.direct_callers_count,
            "transitive_callers_count": self.transitive_callers_count,
            "dependent_files_count": self.dependent_files_count,
            "dependent_modules_count": self.dependent_modules_count,
            "affected_tests_count": self.affected_tests_count,
            "impact_level": self.impact_level,
            "direct_callers": self.direct_callers,
            "transitive_callers": self.transitive_callers,
            "affected_files": self.affected_files,
            "affected_modules": self.affected_modules,
            "affected_tests": self.affected_tests,
        }


class KnowledgeGraphImpactAnalyzer:
    """Computes direct and transitive software change impact using Knowledge Graph relationships."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def analyze(
        self,
        scan_id: str,
        node_id: str,
        max_depth: int = 5,
    ) -> ImpactAnalysisResult:
        """Run impact analysis for a target node."""
        target_node = await self.session.get(KnowledgeGraphNode, node_id)
        if not target_node:
            return ImpactAnalysisResult(
                scan_id=scan_id,
                target_node_id=node_id,
                target_node_name="UNKNOWN",
                target_node_type="UNKNOWN",
                target_file_path=None,
            )

        result = ImpactAnalysisResult(
            scan_id=scan_id,
            target_node_id=target_node.id,
            target_node_name=target_node.display_name,
            target_node_type=target_node.node_type,
            target_file_path=target_node.qualified_name if target_node.node_type == "FILE" else None,
        )

        visited: Set[str] = {node_id}
        queue: List[Tuple[str, int]] = [(node_id, 0)]
        affected_files: Set[str] = set()
        affected_modules: Set[str] = set()
        direct_callers: List[Dict[str, Any]] = []
        transitive_callers: List[Dict[str, Any]] = []

        while queue:
            curr_id, depth = queue.pop(0)
            if depth >= max_depth:
                continue

            # Incoming edges: CALLS, REFERENCES, DEPENDS_ON, IMPORTS
            stmt = (
                select(KnowledgeGraphNode, KnowledgeGraphEdge)
                .join(KnowledgeGraphEdge, KnowledgeGraphNode.id == KnowledgeGraphEdge.source_node_id)
                .where(
                    KnowledgeGraphEdge.target_node_id == curr_id,
                    KnowledgeGraphEdge.scan_id == scan_id,
                )
            )
            res = await self.session.execute(stmt)

            for src_node, edge in res.all():
                if src_node.id in visited:
                    continue
                visited.add(src_node.id)
                queue.append((src_node.id, depth + 1))

                node_summary = {
                    "id": src_node.id,
                    "name": src_node.display_name,
                    "qualified_name": src_node.qualified_name,
                    "node_type": src_node.node_type,
                    "relationship": edge.edge_type,
                    "depth": depth + 1,
                }

                if depth == 0:
                    direct_callers.append(node_summary)
                else:
                    transitive_callers.append(node_summary)

                if src_node.qualified_name and "." in src_node.qualified_name:
                    mod_name = src_node.qualified_name.rsplit(".", 1)[0]
                    affected_modules.add(mod_name)

                if src_node.node_type == "FILE":
                    affected_files.add(src_node.qualified_name)

        result.direct_callers = direct_callers
        result.direct_callers_count = len(direct_callers)
        result.transitive_callers = transitive_callers
        result.transitive_callers_count = len(transitive_callers)
        result.affected_files = sorted(list(affected_files))
        result.dependent_files_count = len(affected_files)
        result.affected_modules = sorted(list(affected_modules))
        result.dependent_modules_count = len(affected_modules)

        # Determine Impact Level
        total_impacted = result.direct_callers_count + result.transitive_callers_count
        if total_impacted > 15 or result.dependent_files_count > 5:
            result.impact_level = "HIGH"
        elif total_impacted > 3 or result.dependent_files_count > 1:
            result.impact_level = "MEDIUM"
        else:
            result.impact_level = "LOW"

        return result
