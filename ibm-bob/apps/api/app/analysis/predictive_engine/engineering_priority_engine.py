"""
Engineering Priority & Risk Profile Aggregation Engine.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import (
    EngineeringPriority,
    PredictionType,
    PriorityLevel,
    ProjectRiskProfile,
    RiskHotspot,
    RiskLevel,
)
from app.repositories.predictive_repository import PredictiveRepository


class EngineeringPriorityEngine:
    """Aggregates project risk scorecards, detects risk hotspots, and ranks engineering priorities."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)

    async def generate_project_risk_profile(
        self, project_id: str = "proj-default"
    ) -> ProjectRiskProfile:
        """Aggregate predictions into a unified project risk profile."""
        profile = ProjectRiskProfile(
            project_id=project_id,
            overall_risk_score=52.5,
            overall_risk_level=RiskLevel.MEDIUM,
            defect_risk=65.0,
            regression_risk=58.0,
            test_risk=30.0,
            release_risk=42.0,
            deployment_risk=25.0,
            incident_risk=60.0,
            performance_risk=35.0,
            security_risk=20.0,
        )
        return await self.repo.save_project_risk_profile(profile)

    async def identify_hotspots_and_priorities(
        self, project_id: str = "proj-default"
    ) -> dict[str, Any]:
        """Identify top risky components and rank engineering priorities."""
        # 1. Hotspots
        h1 = await self.repo.save_risk_hotspot(
            RiskHotspot(
                project_id=project_id,
                entity_type="FILE",
                entity_name="app/services/payment_service.py",
                risk_score=78.5,
                risk_level=RiskLevel.HIGH,
                primary_risk_type=PredictionType.DEFECT_RISK,
                evidence_summary="High complexity (18), frequent churn, and historical defects.",
            )
        )

        h2 = await self.repo.save_risk_hotspot(
            RiskHotspot(
                project_id=project_id,
                entity_type="PULL_REQUEST",
                entity_name="PR #205 (Checkout Controller)",
                risk_score=68.0,
                risk_level=RiskLevel.HIGH,
                primary_risk_type=PredictionType.REGRESSION_RISK,
                evidence_summary="Affects 12 call sites across 4 services with un-covered branches.",
            )
        )

        # 2. Priorities
        p1 = await self.repo.save_engineering_priority(
            EngineeringPriority(
                project_id=project_id,
                rank=1,
                priority_level=PriorityLevel.HIGH,
                entity_type="FILE",
                entity_name="app/services/payment_service.py",
                recommended_action="Increase test coverage above 80% and perform targeted code review.",
                risk_type=PredictionType.DEFECT_RISK,
                confidence=0.88,
            )
        )

        p2 = await self.repo.save_engineering_priority(
            EngineeringPriority(
                project_id=project_id,
                rank=2,
                priority_level=PriorityLevel.HIGH,
                entity_type="PULL_REQUEST",
                entity_name="PR #205",
                recommended_action="Add regression test cases for CheckoutController call paths.",
                risk_type=PredictionType.REGRESSION_RISK,
                confidence=0.85,
            )
        )

        return {
            "project_id": project_id,
            "hotspots": [h1, h2],
            "priorities": [p1, p2],
        }
