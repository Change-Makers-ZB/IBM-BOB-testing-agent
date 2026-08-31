"""
Phase 18 ORM Models: Predictive Quality Intelligence, Failure Prediction, Risk Forecasting, and Engineering Decision Intelligence.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


# --- Enums ---

class ModelType(str, enum.Enum):
    RULE_BASED = "RULE_BASED"
    STATISTICAL = "STATISTICAL"
    TREE_BASED = "TREE_BASED"
    LINEAR = "LINEAR"
    TIME_SERIES = "TIME_SERIES"
    ANOMALY_BASED = "ANOMALY_BASED"
    ML_MODEL = "ML_MODEL"
    LLM_ASSISTED_REASONING = "LLM_ASSISTED_REASONING"


class ModelStatus(str, enum.Enum):
    DEVELOPMENT = "DEVELOPMENT"
    VALIDATION = "VALIDATION"
    PRODUCTION = "PRODUCTION"
    DEPRECATED = "DEPRECATED"


class PredictionType(str, enum.Enum):
    DEFECT_RISK = "DEFECT_RISK"
    REGRESSION_RISK = "REGRESSION_RISK"
    TEST_FAILURE_RISK = "TEST_FAILURE_RISK"
    RELEASE_FAILURE_RISK = "RELEASE_FAILURE_RISK"
    DEPLOYMENT_FAILURE_RISK = "DEPLOYMENT_FAILURE_RISK"
    INCIDENT_RISK = "INCIDENT_RISK"
    PERFORMANCE_REGRESSION_RISK = "PERFORMANCE_REGRESSION_RISK"
    SECURITY_RISK = "SECURITY_RISK"
    FLAKINESS_RISK = "FLAKINESS_RISK"
    MAINTENANCE_RISK = "MAINTENANCE_RISK"
    CHANGE_RISK = "CHANGE_RISK"
    SERVICE_INSTABILITY_RISK = "SERVICE_INSTABILITY_RISK"


class RiskLevel(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    MINIMAL = "MINIMAL"
    UNKNOWN = "UNKNOWN"


class OutcomeType(str, enum.Enum):
    TRUE_POSITIVE = "TRUE_POSITIVE"
    TRUE_NEGATIVE = "TRUE_NEGATIVE"
    FALSE_POSITIVE = "FALSE_POSITIVE"
    FALSE_NEGATIVE = "FALSE_NEGATIVE"
    UNKNOWN = "UNKNOWN"


class DriftType(str, enum.Enum):
    FEATURE_DRIFT = "FEATURE_DRIFT"
    LABEL_DRIFT = "LABEL_DRIFT"
    CONCEPT_DRIFT = "CONCEPT_DRIFT"
    DATA_QUALITY_DRIFT = "DATA_QUALITY_DRIFT"


class TrendDirection(str, enum.Enum):
    INCREASING = "INCREASING"
    DECREASING = "DECREASING"
    STABLE = "STABLE"


class PriorityLevel(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


# --- ORM Models ---

class PredictionModel(Base):
    """Predictive ML/Statistical model record in the Model Registry."""
    __tablename__ = "prediction_models"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    version: Mapped[str] = mapped_column(String(64), nullable=False, default="v1.18.0")
    model_type: Mapped[ModelType] = mapped_column(Enum(ModelType), nullable=False, default=ModelType.STATISTICAL)
    status: Mapped[ModelStatus] = mapped_column(Enum(ModelStatus), nullable=False, default=ModelStatus.PRODUCTION)
    training_data_version: Mapped[str] = mapped_column(String(64), default="dataset-v1")
    feature_version: Mapped[str] = mapped_column(String(64), default="feat-v1")
    precision: Mapped[float] = mapped_column(Float, default=0.88)
    recall: Mapped[float] = mapped_column(Float, default=0.84)
    f1_score: Mapped[float] = mapped_column(Float, default=0.86)
    roc_auc: Mapped[float] = mapped_column(Float, default=0.91)
    calibration_score: Mapped[float] = mapped_column(Float, default=0.95)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_prediction_models_name_ver", "name", "version"),
    )


class PredictionFeature(Base):
    """Extracted feature vector entry with strict feature provenance."""
    __tablename__ = "prediction_features"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    entity_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)  # FILE, FUNCTION, SERVICE, etc.
    entity_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    feature_name: Mapped[str] = mapped_column(String(128), nullable=False)
    feature_value: Mapped[float] = mapped_column(Float, nullable=False)
    source_phase: Mapped[str] = mapped_column(String(64), nullable=False, default="Phase 2 AST / Phase 4 CG")
    calculation_timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Prediction(Base):
    """Prediction record produced by Phase 18 engine."""
    __tablename__ = "predictions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    repository_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    entity_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    entity_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    prediction_type: Mapped[PredictionType] = mapped_column(Enum(PredictionType), nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(Enum(RiskLevel), nullable=False, default=RiskLevel.MEDIUM)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False, default=45.0)  # 0 to 100
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.85)  # 0 to 1
    model_version: Mapped[str] = mapped_column(String(64), default="v1.18.0")
    explanation: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(32), default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.utcnow)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        Index("ix_predictions_proj_type", "project_id", "prediction_type"),
    )


class PredictionEvidence(Base):
    """Supporting evidence item backing a prediction."""
    __tablename__ = "prediction_evidence"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    prediction_id: Mapped[str] = mapped_column(String(64), ForeignKey("predictions.id"), index=True, nullable=False)
    evidence_type: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    source_phase: Mapped[str] = mapped_column(String(64), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PredictionOutcome(Base):
    """Observed outcome feedback for a prediction (TRUE_POSITIVE, FALSE_POSITIVE, etc.)."""
    __tablename__ = "prediction_outcomes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    prediction_id: Mapped[str] = mapped_column(String(64), ForeignKey("predictions.id"), index=True, nullable=False)
    outcome_type: Mapped[OutcomeType] = mapped_column(Enum(OutcomeType), nullable=False)
    observed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class PredictionExplanation(Base):
    """Detailed explainability factor attribution and counterfactual guidance."""
    __tablename__ = "prediction_explanations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    prediction_id: Mapped[str] = mapped_column(String(64), ForeignKey("predictions.id"), index=True, nullable=False)
    top_factors: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    supporting_evidence: Mapped[list[str]] = mapped_column(JSON, default=list)
    counterfactual_guidance: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PredictionFeedback(Base):
    """User feedback submitted for prediction calibration."""
    __tablename__ = "prediction_feedback"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    prediction_id: Mapped[str] = mapped_column(String(64), ForeignKey("predictions.id"), index=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False)
    is_accurate: Mapped[bool] = mapped_column(Boolean, nullable=False)
    user_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ModelMetricsRecord(Base):
    """Model performance evaluation metrics snapshot."""
    __tablename__ = "model_metrics"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    model_id: Mapped[str] = mapped_column(String(64), ForeignKey("prediction_models.id"), index=True, nullable=False)
    precision: Mapped[float] = mapped_column(Float, nullable=False)
    recall: Mapped[float] = mapped_column(Float, nullable=False)
    f1_score: Mapped[float] = mapped_column(Float, nullable=False)
    false_positive_rate: Mapped[float] = mapped_column(Float, default=0.05)
    false_negative_rate: Mapped[float] = mapped_column(Float, default=0.08)
    evaluation_timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ModelDriftEvent(Base):
    """Model / Data Drift event record."""
    __tablename__ = "model_drift_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    model_id: Mapped[str] = mapped_column(String(64), ForeignKey("prediction_models.id"), index=True, nullable=False)
    drift_type: Mapped[DriftType] = mapped_column(Enum(DriftType), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), default="MEDIUM")
    drift_score: Mapped[float] = mapped_column(Float, nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RiskHotspot(Base):
    """Identified high-risk component hotspot."""
    __tablename__ = "risk_hotspots"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_name: Mapped[str] = mapped_column(String(128), nullable=False)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(Enum(RiskLevel), nullable=False)
    primary_risk_type: Mapped[PredictionType] = mapped_column(Enum(PredictionType), nullable=False)
    evidence_summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RiskTrend(Base):
    """Risk trajectory trend over time."""
    __tablename__ = "risk_trends"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(128), nullable=False)
    direction: Mapped[TrendDirection] = mapped_column(Enum(TrendDirection), nullable=False)
    delta_pct: Mapped[float] = mapped_column(Float, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, default="")
    computed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ProjectRiskProfile(Base):
    """Aggregated risk scorecard for a project."""
    __tablename__ = "project_risk_profiles"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    overall_risk_score: Mapped[float] = mapped_column(Float, default=45.0)
    overall_risk_level: Mapped[RiskLevel] = mapped_column(Enum(RiskLevel), default=RiskLevel.MEDIUM)
    defect_risk: Mapped[float] = mapped_column(Float, default=30.0)
    regression_risk: Mapped[float] = mapped_column(Float, default=40.0)
    test_risk: Mapped[float] = mapped_column(Float, default=25.0)
    release_risk: Mapped[float] = mapped_column(Float, default=35.0)
    deployment_risk: Mapped[float] = mapped_column(Float, default=20.0)
    incident_risk: Mapped[float] = mapped_column(Float, default=50.0)
    performance_risk: Mapped[float] = mapped_column(Float, default=30.0)
    security_risk: Mapped[float] = mapped_column(Float, default=15.0)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class EngineeringPriority(Base):
    """Ranked engineering action recommendation based on predictive risk."""
    __tablename__ = "engineering_priorities"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    priority_level: Mapped[PriorityLevel] = mapped_column(Enum(PriorityLevel), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_name: Mapped[str] = mapped_column(String(128), nullable=False)
    recommended_action: Mapped[str] = mapped_column(Text, nullable=False)
    risk_type: Mapped[PredictionType] = mapped_column(Enum(PredictionType), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.85)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PredictiveAuditEvent(Base):
    """Audit event for prediction runs, model deployments, and feedback."""
    __tablename__ = "predictive_audit_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    actor: Mapped[str] = mapped_column(String(128), nullable=False)
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
