"""
Explainability & Counterfactual Guidance Engine for Phase 18.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import Prediction, PredictionExplanation
from app.repositories.predictive_repository import PredictiveRepository


class ExplainabilityEngine:
    """Generates factor attributions, supporting evidence, and counterfactual risk reduction guidance."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)

    async def generate_explanation(
        self, prediction_id: str
    ) -> dict[str, Any]:
        """Fetch explanation and counterfactual guidance for a prediction."""
        pred = await self.repo.get_prediction(prediction_id)
        exp = await self.repo.get_prediction_explanation(prediction_id)

        if not pred:
            return {
                "prediction_id": prediction_id,
                "status": "NOT_FOUND",
                "explanation": "Prediction not found.",
            }

        top_factors = exp.top_factors if exp else []
        guidance = exp.counterfactual_guidance if exp else [
            "Increase test coverage above 80%",
            "Add regression test cases for affected call paths",
        ]

        return {
            "prediction_id": pred.id,
            "entity_type": pred.entity_type,
            "entity_id": pred.entity_id,
            "prediction_type": pred.prediction_type.value,
            "risk_level": pred.risk_level.value,
            "risk_score": pred.risk_score,
            "confidence": f"{int(pred.confidence * 100)}%",
            "non_certainty_disclaimer": "PREDICTION IS NOT CERTAINTY. Elevated predicted risk indicates recommended investigation, not a guaranteed failure.",
            "top_contributing_factors": top_factors,
            "counterfactual_guidance": guidance,
            "explanation_summary": pred.explanation,
        }
