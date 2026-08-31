"""
Async database repository for Phase 18: Predictive Quality Intelligence & Risk Forecasting.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any, Sequence

from sqlalchemy import select, func, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predictive_engine import (
    DriftType,
    EngineeringPriority,
    ModelDriftEvent,
    ModelMetricsRecord,
    ModelStatus,
    ModelType,
    OutcomeType,
    Prediction,
    PredictionEvidence,
    PredictionExplanation,
    PredictionFeature,
    PredictionFeedback,
    PredictionModel,
    PredictionOutcome,
    PredictionType,
    PredictiveAuditEvent,
    PriorityLevel,
    ProjectRiskProfile,
    RiskHotspot,
    RiskLevel,
    RiskTrend,
    TrendDirection,
)


class PredictiveRepository:
    """Async repository providing complete database persistence for Phase 18 Predictive Intelligence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # --- Model Registry ---

    async def get_or_create_active_model(
        self,
        name: str = "default-predictive-engine",
        version: str = "v1.18.0",
        model_type: ModelType = ModelType.STATISTICAL,
    ) -> PredictionModel:
        stmt = select(PredictionModel).where(
            PredictionModel.name == name,
            PredictionModel.version == version,
        )
        res = await self.session.execute(stmt)
        model = res.scalar_one_or_none()
        if not model:
            model = PredictionModel(
                name=name,
                version=version,
                model_type=model_type,
                status=ModelStatus.PRODUCTION,
            )
            self.session.add(model)
            await self.session.commit()
        return model

    async def list_models(self) -> Sequence[PredictionModel]:
        stmt = select(PredictionModel).order_by(PredictionModel.created_at.desc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def record_model_metrics(
        self, model_id: str, precision: float, recall: float, f1: float
    ) -> ModelMetricsRecord:
        rec = ModelMetricsRecord(
            model_id=model_id,
            precision=precision,
            recall=recall,
            f1_score=f1,
        )
        self.session.add(rec)
        await self.session.commit()
        return rec

    async def record_drift_event(
        self, model_id: str, drift_type: DriftType, score: float, details: dict[str, Any]
    ) -> ModelDriftEvent:
        event = ModelDriftEvent(
            model_id=model_id,
            drift_type=drift_type,
            drift_score=score,
            details=details,
        )
        self.session.add(event)
        await self.session.commit()
        return event

    # --- Feature Store ---

    async def save_features(self, features: list[PredictionFeature]) -> list[PredictionFeature]:
        for f in features:
            self.session.add(f)
        await self.session.commit()
        return features

    async def get_features_for_entity(self, entity_id: str) -> Sequence[PredictionFeature]:
        stmt = select(PredictionFeature).where(PredictionFeature.entity_id == entity_id)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- Predictions ---

    async def save_prediction(
        self,
        *,
        project_id: str,
        repository_id: str | None = None,
        entity_type: str,
        entity_id: str,
        prediction_type: PredictionType,
        risk_level: RiskLevel = RiskLevel.MEDIUM,
        risk_score: float = 45.0,
        confidence: float = 0.85,
        model_version: str = "v1.18.0",
        explanation: str = "",
        evidence_list: list[dict[str, Any]] | None = None,
        top_factors: list[dict[str, Any]] | None = None,
        counterfactuals: list[str] | None = None,
    ) -> Prediction:
        pred = Prediction(
            project_id=project_id,
            repository_id=repository_id,
            entity_type=entity_type,
            entity_id=entity_id,
            prediction_type=prediction_type,
            risk_level=risk_level,
            risk_score=risk_score,
            confidence=confidence,
            model_version=model_version,
            explanation=explanation,
        )
        self.session.add(pred)
        await self.session.commit()

        # Save evidence items if provided
        if evidence_list:
            for ev_item in evidence_list:
                ev = PredictionEvidence(
                    prediction_id=pred.id,
                    evidence_type=ev_item.get("evidence_type", "STATISTICAL"),
                    title=ev_item.get("title", "Evidence Factor"),
                    source_phase=ev_item.get("source_phase", "Phase 18 Feature Engine"),
                    details=ev_item.get("details", {}),
                )
                self.session.add(ev)

        # Save explanation if provided
        exp = PredictionExplanation(
            prediction_id=pred.id,
            top_factors=top_factors or [],
            supporting_evidence=[e.get("title", "") for e in (evidence_list or [])],
            counterfactual_guidance=counterfactuals or ["Add regression tests", "Review dependency changes"],
        )
        self.session.add(exp)
        await self.session.commit()
        return pred

    async def get_prediction(self, prediction_id: str) -> Prediction | None:
        stmt = select(Prediction).where(Prediction.id == prediction_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def list_predictions_for_project(
        self, project_id: str, prediction_type: PredictionType | None = None
    ) -> Sequence[Prediction]:
        stmt = select(Prediction).where(Prediction.project_id == project_id)
        if prediction_type:
            stmt = stmt.where(Prediction.prediction_type == prediction_type)
        stmt = stmt.order_by(Prediction.created_at.desc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def get_prediction_explanation(self, prediction_id: str) -> PredictionExplanation | None:
        stmt = select(PredictionExplanation).where(PredictionExplanation.prediction_id == prediction_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    # --- Outcomes & Feedback ---

    async def record_prediction_outcome(
        self, prediction_id: str, outcome_type: OutcomeType, details: dict[str, Any]
    ) -> PredictionOutcome:
        out = PredictionOutcome(
            prediction_id=prediction_id,
            outcome_type=outcome_type,
            details=details,
        )
        self.session.add(out)
        await self.session.commit()
        return out

    async def record_user_feedback(
        self, prediction_id: str, user_id: str, is_accurate: bool, notes: str | None = None
    ) -> PredictionFeedback:
        fb = PredictionFeedback(
            prediction_id=prediction_id,
            user_id=user_id,
            is_accurate=is_accurate,
            user_notes=notes,
        )
        self.session.add(fb)
        await self.session.commit()
        return fb

    # --- Project Risk Profiles & Hotspots ---

    async def save_project_risk_profile(self, profile: ProjectRiskProfile) -> ProjectRiskProfile:
        self.session.add(profile)
        await self.session.commit()
        return profile

    async def get_project_risk_profile(self, project_id: str) -> ProjectRiskProfile | None:
        stmt = select(ProjectRiskProfile).where(ProjectRiskProfile.project_id == project_id).order_by(ProjectRiskProfile.updated_at.desc()).limit(1)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def save_risk_hotspot(self, hotspot: RiskHotspot) -> RiskHotspot:
        self.session.add(hotspot)
        await self.session.commit()
        return hotspot

    async def list_hotspots(self, project_id: str) -> Sequence[RiskHotspot]:
        stmt = select(RiskHotspot).where(RiskHotspot.project_id == project_id).order_by(RiskHotspot.risk_score.desc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def save_engineering_priority(self, prio: EngineeringPriority) -> EngineeringPriority:
        self.session.add(prio)
        await self.session.commit()
        return prio

    async def list_engineering_priorities(self, project_id: str) -> Sequence[EngineeringPriority]:
        stmt = select(EngineeringPriority).where(EngineeringPriority.project_id == project_id).order_by(EngineeringPriority.rank.asc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- Audit Logging ---

    async def add_audit_event(self, actor: str, action: str, details: dict[str, Any]) -> PredictiveAuditEvent:
        audit = PredictiveAuditEvent(actor=actor, action=action, details=details)
        self.session.add(audit)
        await self.session.commit()
        return audit
