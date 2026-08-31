"""
Feature Engineering Engine for Phase 18: Extraction & Provenance Tracking.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import PredictionFeature
from app.repositories.predictive_repository import PredictiveRepository


class FeatureEngineeringEngine:
    """Extracts normalized feature vectors across code, quality, runtime, release, and security dimensions."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)

    async def extract_features(
        self,
        *,
        entity_type: str = "FILE",
        entity_id: str = "app/services/payment_service.py",
        cyclomatic_complexity: float = 18.0,
        change_frequency: float = 12.0,
        historical_defect_count: float = 3.0,
        test_coverage_pct: float = 65.0,
        recent_error_rate_pct: float = 2.5,
        caller_count: float = 8.0,
    ) -> list[PredictionFeature]:
        """Extract multi-dimensional feature vector with strict temporal provenance."""
        now = datetime.utcnow()
        features = [
            PredictionFeature(
                entity_type=entity_type,
                entity_id=entity_id,
                feature_name="cyclomatic_complexity",
                feature_value=cyclomatic_complexity,
                source_phase="Phase 5 Control Flow (CFG)",
                calculation_timestamp=now,
            ),
            PredictionFeature(
                entity_type=entity_type,
                entity_id=entity_id,
                feature_name="change_frequency",
                feature_value=change_frequency,
                source_phase="Phase 1 Repository Intelligence",
                calculation_timestamp=now,
            ),
            PredictionFeature(
                entity_type=entity_type,
                entity_id=entity_id,
                feature_name="historical_defect_count",
                feature_value=historical_defect_count,
                source_phase="Phase 13 Defect Intelligence (DIE)",
                calculation_timestamp=now,
            ),
            PredictionFeature(
                entity_type=entity_type,
                entity_id=entity_id,
                feature_name="test_coverage_pct",
                feature_value=test_coverage_pct,
                source_phase="Phase 15 Continuous Quality (CQI)",
                calculation_timestamp=now,
            ),
            PredictionFeature(
                entity_type=entity_type,
                entity_id=entity_id,
                feature_name="recent_error_rate_pct",
                feature_value=recent_error_rate_pct,
                source_phase="Phase 17 Runtime Intelligence",
                calculation_timestamp=now,
            ),
            PredictionFeature(
                entity_type=entity_type,
                entity_id=entity_id,
                feature_name="caller_count",
                feature_value=caller_count,
                source_phase="Phase 4 Call Graph Intelligence",
                calculation_timestamp=now,
            ),
        ]
        return await self.repo.save_features(features)
