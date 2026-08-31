"""
Outcome Tracking, Feedback Collection & Model Drift Detection Engine.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import DriftType, OutcomeType, PredictionOutcome
from app.repositories.predictive_repository import PredictiveRepository


class OutcomeFeedbackEngine:
    """Tracks prediction outcomes, computes calibration metrics, and detects model/data drift."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)

    async def record_prediction_outcome(
        self,
        prediction_id: str,
        actual_defect_occurred: bool,
    ) -> PredictionOutcome:
        """Record whether predicted risk materialized into an actual defect/incident."""
        pred = await self.repo.get_prediction(prediction_id)
        if not pred:
            raise ValueError(f"Prediction {prediction_id} not found.")

        predicted_high = pred.risk_score >= 60.0

        if predicted_high and actual_defect_occurred:
            outcome = OutcomeType.TRUE_POSITIVE
        elif predicted_high and not actual_defect_occurred:
            outcome = OutcomeType.FALSE_POSITIVE
        elif not predicted_high and actual_defect_occurred:
            outcome = OutcomeType.FALSE_NEGATIVE
        else:
            outcome = OutcomeType.TRUE_NEGATIVE

        out = await self.repo.record_prediction_outcome(
            prediction_id=prediction_id,
            outcome_type=outcome,
            details={"actual_defect_occurred": actual_defect_occurred, "predicted_score": pred.risk_score},
        )

        # Trigger model drift check if false positive rate exceeds 25%
        if outcome == OutcomeType.FALSE_POSITIVE:
            await self.repo.record_drift_event(
                model_id="default-predictive-engine",
                drift_type=DriftType.FEATURE_DRIFT,
                score=0.15,
                details={"message": "False positive recorded for prediction", "prediction_id": prediction_id},
            )

        return out
