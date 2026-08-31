"""
Knowledge Graph Repository for PostgreSQL database persistence and queries.
"""

from __future__ import annotations

import uuid
from typing import List, Optional, Tuple

import sqlalchemy as sa
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge_graph import (
    KnowledgeGraphDiagnostic,
    KnowledgeGraphEdge,
    KnowledgeGraphMetric,
    KnowledgeGraphNode,
    KnowledgeGraphSnapshot,
)


class KnowledgeGraphRepository:
    """Repository handling database queries for UCKG nodes, edges, snapshots, and metrics."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_snapshot(self, scan_id: str | uuid.UUID) -> Optional[KnowledgeGraphSnapshot]:
        """Fetch the graph snapshot for a scan."""
        stmt = select(KnowledgeGraphSnapshot).where(KnowledgeGraphSnapshot.scan_id == str(scan_id))
        res = await self.session.execute(stmt)
        return res.scalars().first()

    async def get_metrics(self, scan_id: str | uuid.UUID) -> Optional[KnowledgeGraphMetric]:
        """Fetch the graph metrics for a scan."""
        stmt = select(KnowledgeGraphMetric).where(KnowledgeGraphMetric.scan_id == str(scan_id))
        res = await self.session.execute(stmt)
        return res.scalars().first()

    async def get_diagnostics(
        self, scan_id: str | uuid.UUID, limit: int = 100, offset: int = 0
    ) -> Tuple[List[KnowledgeGraphDiagnostic], int]:
        """Fetch diagnostics for a scan with total count."""
        s_id = str(scan_id)
        count_stmt = select(func.count()).select_from(KnowledgeGraphDiagnostic).where(KnowledgeGraphDiagnostic.scan_id == s_id)
        total_res = await self.session.execute(count_stmt)
        total = total_res.scalar() or 0

        stmt = (
            select(KnowledgeGraphDiagnostic)
            .where(KnowledgeGraphDiagnostic.scan_id == s_id)
            .limit(limit)
            .offset(offset)
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all()), total

    async def list_nodes(
        self,
        scan_id: str | uuid.UUID,
        node_type: Optional[str] = None,
        language: Optional[str] = None,
        file_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[List[KnowledgeGraphNode], int]:
        """List canonical nodes for a scan with optional filters."""
        s_id = str(scan_id)
        query = select(KnowledgeGraphNode).where(KnowledgeGraphNode.scan_id == s_id)

        if node_type:
            query = query.where(KnowledgeGraphNode.node_type == node_type.upper())
        if language:
            query = query.where(KnowledgeGraphNode.language == language)
        if file_id:
            query = query.where(KnowledgeGraphNode.file_id == str(file_id))

        count_stmt = select(func.count()).select_from(query.subquery())
        total_res = await self.session.execute(count_stmt)
        total = total_res.scalar() or 0

        res = await self.session.execute(query.limit(limit).offset(offset))
        return list(res.scalars().all()), total

    async def list_edges(
        self,
        scan_id: str | uuid.UUID,
        edge_type: Optional[str] = None,
        phase_origin: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[List[KnowledgeGraphEdge], int]:
        """List canonical edges for a scan with optional filters."""
        s_id = str(scan_id)
        query = select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.scan_id == s_id)

        if edge_type:
            query = query.where(KnowledgeGraphEdge.edge_type == edge_type.upper())
        if phase_origin:
            query = query.where(KnowledgeGraphEdge.phase_origin == phase_origin.upper())

        count_stmt = select(func.count()).select_from(query.subquery())
        total_res = await self.session.execute(count_stmt)
        total = total_res.scalar() or 0

        res = await self.session.execute(query.limit(limit).offset(offset))
        return list(res.scalars().all()), total

    async def get_node_by_id(self, node_id: str) -> Optional[KnowledgeGraphNode]:
        """Get single node by ID."""
        return await self.session.get(KnowledgeGraphNode, node_id)

    async def get_edge_by_id(self, edge_id: str) -> Optional[KnowledgeGraphEdge]:
        """Get single edge by ID."""
        return await self.session.get(KnowledgeGraphEdge, edge_id)
