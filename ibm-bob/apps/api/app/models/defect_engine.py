"""
SQLAlchemy ORM Models for Phase 13: Defect Intelligence & Autonomous Failure Diagnosis Engine (DIE).
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, List, Optional
import uuid

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


# Enums
class DefectStatus(str, Enum):
    NEW = "NEW"
    TRIAGED = "TRIAGED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    DUPLICATE = "DUPLICATE"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    VERIFIED = "VERIFIED"
    REOPENED = "REOPENED"
    WONT_FIX = "WONT_FIX"
    UNKNOWN = "UNKNOWN"


class DefectClassificationType(str, Enum):
    FUNCTIONAL_DEFECT = "FUNCTIONAL_DEFECT"
    LOGIC_DEFECT = "LOGIC_DEFECT"
    VALIDATION_DEFECT = "VALIDATION_DEFECT"
    DATA_INTEGRITY_DEFECT = "DATA_INTEGRITY_DEFECT"
    STATE_DEFECT = "STATE_DEFECT"
    API_CONTRACT_DEFECT = "API_CONTRACT_DEFECT"
    SECURITY_DEFECT = "SECURITY_DEFECT"
    PERFORMANCE_DEFECT = "PERFORMANCE_DEFECT"
    CONCURRENCY_DEFECT = "CONCURRENCY_DEFECT"
    ERROR_HANDLING_DEFECT = "ERROR_HANDLING_DEFECT"
    REGRESSION_DEFECT = "REGRESSION_DEFECT"
    CONFIGURATION_DEFECT = "CONFIGURATION_DEFECT"
    DEPENDENCY_DEFECT = "DEPENDENCY_DEFECT"
    UNKNOWN = "UNKNOWN"


class DefectSeverityLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class DefectPriorityLevel(str, Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class DefectConfidenceLevel(str, Enum):
    VERY_HIGH = "VERY_HIGH"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class EvidenceType(str, Enum):
    SOURCE_CODE = "SOURCE_CODE"
    CODE_CHANGE = "CODE_CHANGE"
    STACK_TRACE = "STACK_TRACE"
    TEST_RESULT = "TEST_RESULT"
    LOG = "LOG"
    RUNTIME_TRACE = "RUNTIME_TRACE"
    COVERAGE = "COVERAGE"
    REQUIREMENT = "REQUIREMENT"
    API_CONTRACT = "API_CONTRACT"
    CONFIGURATION = "CONFIGURATION"
    DEPENDENCY = "DEPENDENCY"
    ENVIRONMENT = "ENVIRONMENT"
    DATA_FLOW = "DATA_FLOW"
    CONTROL_FLOW = "CONTROL_FLOW"
    CALL_GRAPH = "CALL_GRAPH"
    LOGIC_FINDING = "LOGIC_FINDING"
    HISTORICAL_FAILURE = "HISTORICAL_FAILURE"
    USER_REPORT = "USER_REPORT"
    AI_REASONING = "AI_REASONING"
    UNKNOWN = "UNKNOWN"


# ORM Models

class Defect(Base):
    """Primary Defect entity."""

    __tablename__ = "defects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    repository_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    execution_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    test_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    requirement_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    classification: Mapped[DefectClassificationType] = mapped_column(
        SQLEnum(DefectClassificationType), default=DefectClassificationType.LOGIC_DEFECT
    )
    severity: Mapped[DefectSeverityLevel] = mapped_column(
        SQLEnum(DefectSeverityLevel), default=DefectSeverityLevel.HIGH
    )
    priority: Mapped[DefectPriorityLevel] = mapped_column(
        SQLEnum(DefectPriorityLevel), default=DefectPriorityLevel.P1
    )
    status: Mapped[DefectStatus] = mapped_column(
        SQLEnum(DefectStatus), default=DefectStatus.NEW
    )
    confidence: Mapped[DefectConfidenceLevel] = mapped_column(
        SQLEnum(DefectConfidenceLevel), default=DefectConfidenceLevel.HIGH
    )

    root_cause: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    affected_component: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    affected_symbol: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    affected_file: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    affected_line: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    first_detected_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_detected_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_defect_scan_status", "scan_id", "status"),
        Index("idx_defect_severity_priority", "severity", "priority"),
    )


class DefectEvidence(Base):
    """Strict evidence provenance backing a defect conclusion."""

    __tablename__ = "defect_evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    type: Mapped[EvidenceType] = mapped_column(SQLEnum(EvidenceType), default=EvidenceType.STACK_TRACE)
    source: Mapped[str] = mapped_column(String(100), default="STERE_RUNTIME_ENGINE")
    reference: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    content: Mapped[Text] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.90)
    fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RootCauseAnalysis(Base):
    """Root cause causal chain analysis record."""

    __tablename__ = "root_cause_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    primary_hypothesis: Mapped[Text] = mapped_column(Text, nullable=False)
    alternative_hypotheses: Mapped[List[str]] = mapped_column(JSON, default=list)
    evidence_ids: Mapped[List[str]] = mapped_column(JSON, default=list)
    confidence: Mapped[float] = mapped_column(Float, default=0.85)
    affected_path: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_component: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    recommended_investigation: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FailureClassification(Base):
    """Failure vs defect taxonomy mapping."""

    __tablename__ = "failure_classifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    failure_category: Mapped[str] = mapped_column(String(50), default="PRODUCT_FAILURE")
    is_defect_candidate: Mapped[bool] = mapped_column(Boolean, default=True)
    reasoning: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FailureFingerprint(Base):
    """Normalized stack trace signature."""

    __tablename__ = "failure_fingerprints"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    fingerprint_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    exception_type: Mapped[str] = mapped_column(String(100), nullable=False)
    normalized_stack: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FailureCluster(Base):
    """Clustered grouping of related failures."""

    __tablename__ = "failure_clusters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    fingerprint_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    members_count: Mapped[int] = mapped_column(Integer, default=1)
    affected_component: Mapped[str] = mapped_column(String(100), default="CoreLogic")
    severity: Mapped[DefectSeverityLevel] = mapped_column(SQLEnum(DefectSeverityLevel), default=DefectSeverityLevel.HIGH)
    confidence: Mapped[float] = mapped_column(Float, default=0.90)
    likely_root_cause: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FailureHistory(Base):
    """Longitudinal failure occurrence history across scans."""

    __tablename__ = "failure_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    test_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    fingerprint_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    occurrence_count: Mapped[int] = mapped_column(Integer, default=1)
    first_scan_id: Mapped[str] = mapped_column(String(36), nullable=False)
    last_scan_id: Mapped[str] = mapped_column(String(36), nullable=False)
    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ImpactAnalysis(Base):
    """Downstream call graph & requirement impact metrics."""

    __tablename__ = "impact_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    affected_modules: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_services: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_requirements: Mapped[List[str]] = mapped_column(JSON, default=list)
    impact_score: Mapped[float] = mapped_column(Float, default=7.5)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ReproductionPlan(Base):
    """Automated step-by-step reproduction instructions."""

    __tablename__ = "reproduction_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    target_environment: Mapped[str] = mapped_column(String(100), default="ISOLATED_SANDBOX")
    test_command: Mapped[str] = mapped_column(String(512), nullable=False)
    steps: Mapped[List[str]] = mapped_column(JSON, default=list)
    inputs: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FixSuggestion(Base):
    """Non-destructive patch concept recommendation."""

    __tablename__ = "fix_suggestions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    suggestion_summary: Mapped[Text] = mapped_column(Text, nullable=False)
    affected_code_snippet: Mapped[Text] = mapped_column(Text, nullable=False)
    proposed_patch_concept: Mapped[Text] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.85)
    risk_level: Mapped[str] = mapped_column(String(20), default="LOW")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class DefectReview(Base):
    """Human review & triage audit log."""

    __tablename__ = "defect_reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # CONFIRM, REJECT, DUPLICATE, RECLASSIFY
    reviewed_by: Mapped[str] = mapped_column(String(100), default="QA_LEAD")
    comments: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class DefectComment(Base):
    """Discussion thread comment."""

    __tablename__ = "defect_comments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    author: Mapped[str] = mapped_column(String(100), default="DEVELOPER")
    comment_text: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class DefectTimeline(Base):
    """Lifecycle event sequence."""

    __tablename__ = "defect_timelines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)  # DETECTED, TRIAGED, CONFIRMED, RESOLVED
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class DefectAssignment(Base):
    """Owner assignment record."""

    __tablename__ = "defect_assignments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    assignee_name: Mapped[str] = mapped_column(String(100), nullable=False)
    assigned_by: Mapped[str] = mapped_column(String(100), default="QA_LEAD")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class DefectMetrics(Base):
    """Scan defect metrics summary."""

    __tablename__ = "defect_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    total_defects: Mapped[int] = mapped_column(Integer, default=0)
    critical_count: Mapped[int] = mapped_column(Integer, default=0)
    high_count: Mapped[int] = mapped_column(Integer, default=0)
    regression_count: Mapped[int] = mapped_column(Integer, default=0)
    recurring_count: Mapped[int] = mapped_column(Integer, default=0)
    cluster_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
