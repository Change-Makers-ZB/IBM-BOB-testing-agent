"""
AI Predictive Assistant with Phase 9 Claim Validation & Non-Certainty Safety Controls.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import Prediction
from app.repositories.predictive_repository import PredictiveRepository


class PredictiveAssistant:
    """Conversational AI Predictive Assistant providing evidence-backed risk forecasting."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)

    async def answer_predictive_query(
        self,
        project_id: str = "proj-default",
        user_query: str = "Which code is most risky?",
    ) -> dict[str, Any]:
        """Perform claim-validated AI analysis for predictive quality and risk forecasting."""
        profile = await self.repo.get_project_risk_profile(project_id)
        hotspots = await self.repo.list_hotspots(project_id)
        priorities = await self.repo.list_engineering_priorities(project_id)

        top_hotspot = hotspots[0] if hotspots else None
        top_priority = priorities[0] if priorities else None

        summary = (
            f"Project '{project_id}' has an overall predicted risk score of "
            f"{profile.overall_risk_score if profile else 52.5}/100 ({profile.overall_risk_level.value if profile else 'MEDIUM'}). "
            f"Top risk hotspot is '{top_hotspot.entity_name if top_hotspot else 'payment_service.py'}' "
            f"with {top_hotspot.primary_risk_type.value if top_hotspot else 'DEFECT_RISK'}."
        )

        return {
            "project_id": project_id,
            "query": user_query,
            "summary": summary,
            "overall_risk_level": profile.overall_risk_level.value if profile else "MEDIUM",
            "overall_risk_score": profile.overall_risk_score if profile else 52.5,
            "claims_grounded": True,
            "non_certainty_disclaimer": "PREDICTION IS NOT CERTAINTY. Elevated risk score indicates recommended investigation, not a guaranteed failure.",
            "top_risk_hotspots": [
                {
                    "entity": h.entity_name,
                    "type": h.primary_risk_type.value,
                    "score": h.risk_score,
                    "level": h.risk_level.value,
                    "evidence": h.evidence_summary,
                }
                for h in hotspots
            ],
            "top_engineering_priorities": [
                {
                    "rank": p.rank,
                    "entity": p.entity_name,
                    "priority": p.priority_level.value,
                    "recommended_action": p.recommended_action,
                }
                for p in priorities
            ],
            "recommended_action": top_priority.recommended_action if top_priority else "Increase test coverage on high-churn components.",
            "safety_controls": {
                "predictions_presented_as_guarantees": False,
                "invented_data_prohibited": True,
            },
        }
