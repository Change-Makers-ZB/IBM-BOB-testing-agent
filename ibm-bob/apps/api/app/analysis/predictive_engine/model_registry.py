"""
Model Registry & Version Governance Engine.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import ModelMetricsRecord, ModelStatus, ModelType, PredictionModel
from app.repositories.predictive_repository import PredictiveRepository


class ModelRegistryEngine:
    """Manages prediction model lifecycle, version governance, metric tracking, and model rollbacks."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)

    async def get_active_production_model(self) -> PredictionModel:
        return await self.repo.get_or_create_active_model()

    async def evaluate_model_performance(
        self,
        model_id: str,
        true_positives: int,
        false_positives: int,
        true_negatives: int,
        false_negatives: int,
    ) -> ModelMetricsRecord:
        """Compute precision, recall, F1-score with class-imbalance awareness."""
        precision = (
            true_positives / max(1, true_positives + false_positives)
        )
        recall = (
            true_positives / max(1, true_positives + false_negatives)
        )
        f1 = (
            2 * (precision * recall) / max(0.001, precision + recall)
        )
        return await self.repo.record_model_metrics(model_id, precision, recall, f1)
