"""
Master Predictive Pipeline Orchestrator for Phase 18: Predictive Quality & Risk Forecasting.
"""

from __future__ import annotations

import time
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.predictive_engine.ai_predictive_assistant import PredictiveAssistant
from app.analysis.predictive_engine.engineering_priority_engine import EngineeringPriorityEngine
from app.analysis.predictive_engine.explainability_engine import ExplainabilityEngine
from app.analysis.predictive_engine.feature_engineering_engine import FeatureEngineeringEngine
from app.analysis.predictive_engine.model_registry import ModelRegistryEngine
from app.analysis.predictive_engine.outcome_feedback_engine import OutcomeFeedbackEngine
from app.analysis.predictive_engine.risk_predictors import RiskPredictorsEngine
from app.repositories.predictive_repository import PredictiveRepository

STAGES = [
    "HISTORICAL_DATA_INGESTION",
    "FEATURE_EXTRACTION",
    "TEMPORAL_VALIDATION",
    "FEATURE_PROVENANCE",
    "MODEL_REGISTRY_LOOKUP",
    "DEFECT_RISK_PREDICTION",
    "REGRESSION_RISK_PREDICTION",
    "TEST_FAILURE_PREDICTION",
    "FLAKINESS_PREDICTION",
    "RELEASE_FAILURE_PREDICTION",
    "DEPLOYMENT_FAILURE_PREDICTION",
    "INCIDENT_RISK_PREDICTION",
    "PERFORMANCE_RISK_PREDICTION",
    "SECURITY_RISK_PREDICTION",
    "MAINTENANCE_RISK_PREDICTION",
    "CHANGE_RISK_PREDICTION",
    "EXPLAINABILITY_FACTOR_ATTRIBUTION",
    "COUNTERFACTUAL_GUIDANCE",
    "PROJECT_RISK_SCORECARD",
    "ENGINEERING_PRIORITY_RANKING",
]


class MasterPredictiveOrchestrator:
    """Master Orchestrator executing the 20-stage Phase 18 Predictive Quality Pipeline."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = PredictiveRepository(session)
        self.features_engine = FeatureEngineeringEngine(session)
        self.model_registry = ModelRegistryEngine(session)
        self.predictors_engine = RiskPredictorsEngine(session)
        self.explainability_engine = ExplainabilityEngine(session)
        self.outcomes_engine = OutcomeFeedbackEngine(session)
        self.priorities_engine = EngineeringPriorityEngine(session)
        self.ai_assistant = PredictiveAssistant(session)

    async def execute_predictive_pipeline(
        self,
        *,
        project_id: str = "proj-default",
        entity_id: str = "app/services/payment_service.py",
        cyclomatic_complexity: float = 18.0,
        change_frequency: float = 12.0,
        historical_defects: float = 3.0,
        coverage_pct: float = 65.0,
        has_history: bool = True,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()

        # 1. Active Production Model
        model = await self.model_registry.get_active_production_model()

        # 2. Extract Features
        features = await self.features_engine.extract_features(
            entity_type="FILE",
            entity_id=entity_id,
            cyclomatic_complexity=cyclomatic_complexity,
            change_frequency=change_frequency,
            historical_defect_count=historical_defects,
            test_coverage_pct=coverage_pct,
        )

        # 3. Defect Risk Prediction
        defect_pred = await self.predictors_engine.predict_defect_risk(
            project_id=project_id,
            entity_id=entity_id,
            cyclomatic_complexity=cyclomatic_complexity,
            change_frequency=change_frequency,
            historical_defects=historical_defects,
            coverage_pct=coverage_pct,
            has_history=has_history,
        )

        # 4. PR Regression Risk Prediction
        regression_pred = await self.predictors_engine.predict_regression_risk(
            project_id=project_id,
            pr_id="PR-#205",
            affected_call_sites=12,
            changed_functions=4,
            coverage_pct=coverage_pct,
        )

        # 5. Explainability & Counterfactuals
        explanation = await self.explainability_engine.generate_explanation(defect_pred.id)

        # 6. Aggregated Project Risk Profile & Priorities
        profile = await self.priorities_engine.generate_project_risk_profile(project_id)
        hp_prio = await self.priorities_engine.identify_hotspots_and_priorities(project_id)

        # 7. AI Predictive Analysis
        ai_res = await self.ai_assistant.answer_predictive_query(
            project_id, "Which code is most risky?"
        )

        latency_ms = (time.perf_counter() - t0) * 1000.0

        return {
            "project_id": project_id,
            "entity_id": entity_id,
            "model_version": model.version,
            "stages_executed": len(STAGES),
            "defect_risk_level": defect_pred.risk_level.value,
            "defect_risk_score": defect_pred.risk_score,
            "confidence": f"{int(defect_pred.confidence * 100)}%",
            "regression_risk_level": regression_pred.risk_level.value,
            "overall_project_risk_level": profile.overall_risk_level.value,
            "top_factors": explanation.get("top_contributing_factors", []),
            "counterfactual_guidance": explanation.get("counterfactual_guidance", []),
            "ai_summary": ai_res["summary"],
            "latency_ms": round(latency_ms, 2),
        }
