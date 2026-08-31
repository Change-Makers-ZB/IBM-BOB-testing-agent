"""
FastAPI REST API router for Phase 18: Predictive Quality Intelligence, Risk Forecasting & Model Governance.
"""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.predictive_engine.ai_predictive_assistant import PredictiveAssistant
from app.analysis.predictive_engine.explainability_engine import ExplainabilityEngine
from app.analysis.predictive_engine.master_predictive_orchestrator import MasterPredictiveOrchestrator
from app.analysis.predictive_engine.model_registry import ModelRegistryEngine
from app.analysis.predictive_engine.outcome_feedback_engine import OutcomeFeedbackEngine
from app.config.database import get_db
from app.repositories.predictive_repository import PredictiveRepository

router = APIRouter(prefix="/predictions", tags=["predictive-quality"])


# --- Request Schemas ---

class PredictionAnalyzeRequest(BaseModel):
    project_id: str = Field(default="proj-default")
    entity_id: str = Field(default="app/services/payment_service.py")
    cyclomatic_complexity: float = Field(default=18.0)
    change_frequency: float = Field(default=12.0)
    historical_defects: float = Field(default=3.0)
    coverage_pct: float = Field(default=65.0)
    has_history: bool = Field(default=True)


class OutcomeRecordRequest(BaseModel):
    actual_defect_occurred: bool = Field(...)


class UserFeedbackRequest(BaseModel):
    user_id: str = Field(default="user-1")
    is_accurate: bool = Field(...)
    notes: str | None = None


class PredictiveAssistantRequest(BaseModel):
    project_id: str = Field(default="proj-default")
    query: str = Field(default="Which code is most risky?")


# --- Endpoints ---

@router.post("/analyze")
async def analyze_predictive_risk(req: PredictionAnalyzeRequest, db: AsyncSession = Depends(get_db)):
    orch = MasterPredictiveOrchestrator(db)
    return await orch.execute_predictive_pipeline(
        project_id=req.project_id,
        entity_id=req.entity_id,
        cyclomatic_complexity=req.cyclomatic_complexity,
        change_frequency=req.change_frequency,
        historical_defects=req.historical_defects,
        coverage_pct=req.coverage_pct,
        has_history=req.has_history,
    )


@router.get("")
async def list_predictions(project_id: str = "proj-default", db: AsyncSession = Depends(get_db)):
    repo = PredictiveRepository(db)
    preds = await repo.list_predictions_for_project(project_id)
    return {"project_id": project_id, "predictions": preds}


@router.get("/{prediction_id}")
async def get_prediction(prediction_id: str, db: AsyncSession = Depends(get_db)):
    repo = PredictiveRepository(db)
    pred = await repo.get_prediction(prediction_id)
    if not pred:
        raise HTTPException(status_code=404, detail=f"Prediction {prediction_id} not found")
    exp_engine = ExplainabilityEngine(db)
    explanation = await exp_engine.generate_explanation(prediction_id)
    return {"prediction": pred, "explanation": explanation}


@router.post("/{prediction_id}/outcome")
async def record_prediction_outcome(prediction_id: str, req: OutcomeRecordRequest, db: AsyncSession = Depends(get_db)):
    engine = OutcomeFeedbackEngine(db)
    outcome = await engine.record_prediction_outcome(prediction_id, req.actual_defect_occurred)
    return {"status": "RECORDED", "outcome_type": outcome.outcome_type.value}


@router.post("/{prediction_id}/feedback")
async def record_user_feedback(prediction_id: str, req: UserFeedbackRequest, db: AsyncSession = Depends(get_db)):
    repo = PredictiveRepository(db)
    fb = await repo.record_user_feedback(prediction_id, req.user_id, req.is_accurate, req.notes)
    return {"status": "FEEDBACK_RECEIVED", "feedback_id": fb.id}


@router.get("/projects/{project_id}/risk")
async def get_project_risk_scorecard(project_id: str, db: AsyncSession = Depends(get_db)):
    repo = PredictiveRepository(db)
    profile = await repo.get_project_risk_profile(project_id)
    if not profile:
        orch = MasterPredictiveOrchestrator(db)
        await orch.execute_predictive_pipeline(project_id=project_id)
        profile = await repo.get_project_risk_profile(project_id)
    hotspots = await repo.list_hotspots(project_id)
    priorities = await repo.list_engineering_priorities(project_id)
    return {
        "project_id": project_id,
        "risk_profile": profile,
        "hotspots": hotspots,
        "engineering_priorities": priorities,
    }


@router.get("/models")
async def list_models(db: AsyncSession = Depends(get_db)):
    repo = PredictiveRepository(db)
    models = await repo.list_models()
    return {"models": models}


@router.post("/assistant")
async def query_predictive_assistant(req: PredictiveAssistantRequest, db: AsyncSession = Depends(get_db)):
    assistant = PredictiveAssistant(db)
    return await assistant.answer_predictive_query(req.project_id, req.query)
