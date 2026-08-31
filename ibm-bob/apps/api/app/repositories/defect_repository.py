"""
Async Database Repository for Phase 13: Defect Intelligence Engine (DIE).
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.defect_engine import (
    Defect,
    DefectEvidence,
    DefectReview,
    DefectSeverityLevel,
    DefectStatus,
    FailureClassification,
    FailureCluster,
    FailureFingerprint,
    FixSuggestion,
    ReproductionPlan,
    RootCauseAnalysis,
)


class DefectRepository:
    """Async repository handling Phase 13 DIE persistence and queries."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_defect_analysis(
        self,
        *,
        defect: Defect,
        evidence: DefectEvidence,
        rca: RootCauseAnalysis,
        fingerprint: FailureFingerprint,
        cluster: FailureCluster,
        repro_plan: ReproductionPlan,
        fix_suggestion: FixSuggestion,
        failure_cls: FailureClassification,
    ) -> None:
        self.session.add(defect)
        self.session.add(evidence)
        self.session.add(rca)
        self.session.add(fingerprint)
        self.session.add(cluster)
        self.session.add(repro_plan)
        self.session.add(fix_suggestion)
        self.session.add(failure_cls)
        await self.session.flush()

    async def get_summary(self, scan_id: str) -> dict[str, Any]:
        defects = list((await self.session.scalars(select(Defect).where(Defect.scan_id == scan_id))).all())
        clusters = list((await self.session.scalars(select(FailureCluster).where(FailureCluster.scan_id == scan_id))).all())

        tot = len(defects)
        critical = sum(1 for d in defects if d.severity == DefectSeverityLevel.CRITICAL)
        high = sum(1 for d in defects if d.severity == DefectSeverityLevel.HIGH)
        regressions = sum(1 for d in defects if d.classification.value == "REGRESSION_DEFECT")

        return {
            "scan_id": scan_id,
            "total_defects": tot,
            "critical_count": critical,
            "high_count": high,
            "regression_count": regressions,
            "cluster_count": len(clusters),
            "unresolved_count": sum(1 for d in defects if d.status == DefectStatus.NEW),
            "confidence_score": "HIGH (0.90)",
        }

    async def get_defects(self, scan_id: str) -> list[Defect]:
        res = await self.session.scalars(select(Defect).where(Defect.scan_id == scan_id))
        return list(res.all())

    async def get_defect_by_id(self, defect_id: str) -> Defect | None:
        res = await self.session.scalars(select(Defect).where(Defect.id == defect_id))
        return res.first()

    async def get_root_cause(self, defect_id: str) -> RootCauseAnalysis | None:
        res = await self.session.scalars(select(RootCauseAnalysis).where(RootCauseAnalysis.defect_id == defect_id))
        return res.first()

    async def get_reproduction_plan(self, defect_id: str) -> ReproductionPlan | None:
        res = await self.session.scalars(select(ReproductionPlan).where(ReproductionPlan.defect_id == defect_id))
        return res.first()

    async def get_fix_suggestion(self, defect_id: str) -> FixSuggestion | None:
        res = await self.session.scalars(select(FixSuggestion).where(FixSuggestion.defect_id == defect_id))
        return res.first()

    async def add_review(self, review: DefectReview) -> None:
        self.session.add(review)
        await self.session.flush()
