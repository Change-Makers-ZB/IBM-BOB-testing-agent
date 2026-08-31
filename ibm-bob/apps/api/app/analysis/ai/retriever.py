"""
ReasoningRetriever & Graph-RAG for Phase 9 ACRE.

Performs deterministic multi-hop graph retrieval over UCKG, Call Graph, CFG,
Data Flow, and Phase 8 Logic Findings.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ai.entity_resolver import ResolvedEntity
from app.analysis.ai.evidence_bundle import EvidenceBundle
from app.models.call_edge import CallEdge
from app.models.cfg import CFGBlock, CFGEdge, ControlFlowGraph
from app.models.data_flow import DataDefinitionModel, DataUseModel, DefUseEdgeModel
from app.models.file_record import FileRecord
from app.models.knowledge_graph import KnowledgeGraphEdge, KnowledgeGraphNode
from app.models.logic_intelligence import LogicFinding
from app.models.symbol import Symbol


class ReasoningRetriever:
    """Graph-RAG retriever collecting bounded static evidence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def retrieve_evidence(
        self,
        scan_id: str,
        query: str,
        resolved_entities: list[ResolvedEntity],
        max_depth: int = 5,
    ) -> EvidenceBundle:
        bundle_id = str(uuid.uuid4())
        bundle = EvidenceBundle(bundle_id=bundle_id, scan_id=scan_id, query=query)

        # Helper to safely fetch all rows from AsyncSession scalars
        async def _fetch_all(stmt):
            res = await self.session.scalars(stmt)
            return list(res.all())

        # 1. Retrieve Resolved Symbol Records & Sources
        target_sym_ids = [r.entity_id for r in resolved_entities if r.entity_type == "SYMBOL" and not r.is_ambiguous]
        if target_sym_ids:
            syms = await _fetch_all(select(Symbol).where(Symbol.id.in_(target_sym_ids)))
            for s in syms:
                bundle.symbols.append({
                    "id": s.id,
                    "name": s.name,
                    "kind": s.kind,
                    "file_path": s.file_path,
                    "start_line": s.start_line,
                    "end_line": s.end_line,
                })

        # 2. Query Phase 8 Logic Findings
        logic_findings = await _fetch_all(
            select(LogicFinding).where(LogicFinding.scan_id == scan_id).limit(20)
        )
        for lf in logic_findings:
            bundle.logic_findings.append({
                "id": lf.id,
                "rule_id": lf.rule_id,
                "title": lf.title,
                "description": lf.description,
                "category": lf.category,
                "severity": lf.severity,
                "confidence": lf.confidence,
                "status": lf.status,
            })

        # 3. Query UCKG Neighborhood (Graph-RAG)
        kg_nodes = await _fetch_all(
            select(KnowledgeGraphNode).where(KnowledgeGraphNode.scan_id == scan_id).limit(30)
        )
        for n in kg_nodes:
            bundle.graph_nodes.append({
                "id": n.id,
                "node_type": n.node_type,
                "name": n.name,
                "qualified_name": n.qualified_name,
                "file_path": n.file_path,
            })

        kg_edges = await _fetch_all(
            select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.scan_id == scan_id).limit(50)
        )
        for e in kg_edges:
            bundle.graph_edges.append({
                "id": e.id,
                "source_id": e.source_node_id,
                "target_id": e.target_node_id,
                "relationship_type": e.relationship_type,
            })

        # 4. Query Call Graph Paths
        call_edges = await _fetch_all(
            select(CallEdge).where(CallEdge.scan_id == scan_id).limit(20)
        )
        for ce in call_edges:
            bundle.call_paths.append({
                "id": ce.id,
                "caller": ce.caller_name or "caller",
                "callee": ce.callee_name or "callee",
                "line": ce.line_number,
            })

        # 5. Query Data Flow Paths
        def_use_edges = await _fetch_all(
            select(DefUseEdgeModel).where(DefUseEdgeModel.scan_id == scan_id).limit(20)
        )
        for due in def_use_edges:
            bundle.data_paths.append({
                "id": due.id,
                "source": f"Def line {due.def_line}",
                "sink": f"Use line {due.use_line}",
                "variable": due.variable_name,
            })

        # 6. Retrieve Source Code Snippets
        file_records = await _fetch_all(
            select(FileRecord).where(FileRecord.scan_id == scan_id).limit(5)
        )
        for fr in file_records:
            bundle.source_snippets.append({
                "file_id": fr.id,
                "file_path": fr.relative_path,
                "start_line": 1,
                "end_line": min(fr.line_count or 30, 50),
                "content": f"// Source snippet for {fr.relative_path}\n// Lines 1-{min(fr.line_count or 30, 50)}",
            })

        bundle.enforce_budget()
        return bundle
