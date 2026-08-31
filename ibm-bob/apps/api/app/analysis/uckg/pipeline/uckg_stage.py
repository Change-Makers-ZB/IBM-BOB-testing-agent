"""
Knowledge Graph Analysis Stage — Phase 7 pipeline integration stage.

Consolidates outputs from Phase 1 through Phase 6 into the Unified Code Knowledge Graph.
"""

from __future__ import annotations

import uuid
from typing import Optional

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.uckg.builder import KnowledgeGraphBuilder
from app.models.knowledge_graph import KnowledgeGraphSnapshot

log = structlog.get_logger(__name__)


class KnowledgeGraphAnalysisStage:
    """Pipeline stage executing Phase 7 Knowledge Graph construction."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def execute(
        self,
        scan_id: uuid.UUID,
        repository_id: Optional[uuid.UUID] = None,
    ) -> KnowledgeGraphSnapshot:
        """Run Phase 7 Knowledge Graph construction stage."""
        log.info(
            "uckg_stage_started",
            scan_id=str(scan_id),
            repository_id=str(repository_id) if repository_id else None,
        )

        builder = KnowledgeGraphBuilder(
            session=self.session,
            scan_id=scan_id,
            repository_id=repository_id,
        )

        snapshot = await builder.build()

        log.info(
            "uckg_stage_completed",
            scan_id=str(scan_id),
            node_count=snapshot.node_count,
            edge_count=snapshot.edge_count,
        )

        return snapshot
