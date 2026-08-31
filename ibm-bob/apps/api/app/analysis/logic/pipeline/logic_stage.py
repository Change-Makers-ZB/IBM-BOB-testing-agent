"""
Phase 8 Pipeline Stage — Logic Analysis Stage.

Wraps LogicAnalysisEngine for execution as a stage in ScanService.
"""

from __future__ import annotations

import time
import structlog
from sqlalchemy.ext.asyncio import AsyncSession

import app.analysis.logic.rules  # Ensures all rules are imported & registered
from app.analysis.logic.engine import LogicAnalysisEngine
from app.models.logic_intelligence import LogicAnalysisMetricsModel

log = structlog.get_logger(__name__)


class LogicAnalysisStage:
    """Pipeline stage executing Phase 8 Logic Intelligence Engine."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, scan_id: str, repository_id: str, project_id: str | None = None) -> LogicAnalysisMetricsModel:
        start_time = time.perf_counter()
        log.info("logic_stage_started", scan_id=scan_id, repository_id=repository_id)

        engine = LogicAnalysisEngine(self.session)
        metrics = await engine.run(scan_id, repository_id, project_id)

        duration_s = time.perf_counter() - start_time
        log.info(
            "logic_stage_completed",
            scan_id=scan_id,
            duration_s=round(duration_s, 3),
            total_findings=metrics.total_findings,
            critical=metrics.critical_findings,
            high=metrics.high_findings,
        )

        return metrics
