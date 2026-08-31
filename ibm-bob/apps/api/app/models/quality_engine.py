"""
SQLAlchemy ORM models for Phase 15: Continuous Quality Intelligence Engine (CQI / CQO).
"""

from __future__ import annotations

from datetime import datetime, timezone
import enum
import uuid
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


# ── ENUMS ──────────────────────────────────────────────────────────────────

class SCMType(str, enum.Enum):
    GIT = "GIT"
    GITHUB = "GITHUB"
    GITLAB = "GITLAB"
    BITBUCKET = "BITBUCKET"
    AZURE_DEVOPS = "AZURE_DEVOPS"
    GENERIC_GIT = "GENERIC_GIT"


class ChangeEventType(str, enum.Enum):
    COMMIT = "COMMIT"
    PUSH = "PUSH"
    PULL_REQUEST_OPENED = "PULL_REQUEST_OPENED"
    PULL_REQUEST_UPDATED = "PULL_REQUEST_UPDATED"
    PULL_REQUEST_REOPENED = "PULL_REQUEST_REOPENED"
    PULL_REQUEST_SYNCHRONIZED = "PULL_REQUEST_SYNCHRONIZED"
    PULL_REQUEST_MERGED = "PULL_REQUEST_MERGED"
    PULL_REQUEST_CLOSED = "PULL_REQUEST_CLOSED"
    MERGE_REQUEST = "MERGE_REQUEST"
    TAG_CREATED = "TAG_CREATED"
    RELEASE_CREATED = "RELEASE_CREATED"
    MANUAL_SCAN = "MANUAL_SCAN"
    SCHEDULED_SCAN = "SCHEDULED_SCAN"


class ChangeCategory(str, enum.Enum):
    DOCUMENTATION = "DOCUMENTATION"
    TEST_ONLY = "TEST_ONLY"
    CONFIGURATION = "CONFIGURATION"
    DEPENDENCY = "DEPENDENCY"
    BUSINESS_LOGIC = "BUSINESS_LOGIC"
    API = "API"
    DATABASE = "DATABASE"
    SECURITY = "SECURITY"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    UI = "UI"
    BUILD = "BUILD"
    UNKNOWN = "UNKNOWN"


class ContinuousRiskLevel(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class TestSelectionStrategy(str, enum.Enum):
    DIRECT = "DIRECT"
    AFFECTED = "AFFECTED"
    TRANSITIVE = "TRANSITIVE"
    RISK_BASED = "RISK_BASED"
    REQUIREMENT_BASED = "REQUIREMENT_BASED"
    REGRESSION = "REGRESSION"
    FULL_SUITE = "FULL_SUITE"


class CIStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    TIMEOUT = "TIMEOUT"
    ERROR = "ERROR"
    UNKNOWN = "UNKNOWN"


class PipelineStageStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    PASSED = "PASSED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    BLOCKED = "BLOCKED"


class GateRuleType(str, enum.Enum):
    TEST_FAILURE = "TEST_FAILURE"
    NEW_DEFECT = "NEW_DEFECT"
    CRITICAL_DEFECT = "CRITICAL_DEFECT"
    HIGH_DEFECT = "HIGH_DEFECT"
    SECURITY_FINDING = "SECURITY_FINDING"
    COVERAGE_REGRESSION = "COVERAGE_REGRESSION"
    NEW_STATIC_FINDING = "NEW_STATIC_FINDING"
    BUILD_FAILURE = "BUILD_FAILURE"
    TEST_FLAKINESS = "TEST_FLAKINESS"
    PERFORMANCE_REGRESSION = "PERFORMANCE_REGRESSION"
    API_CONTRACT_FAILURE = "API_CONTRACT_FAILURE"
    REPAIR_FAILURE = "REPAIR_FAILURE"


class GateDecision(str, enum.Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARN = "WARN"
    BLOCKED = "BLOCKED"
    UNKNOWN = "UNKNOWN"


class ReleaseStatus(str, enum.Enum):
    READY = "READY"
    NOT_READY = "NOT_READY"
    WARNING = "WARNING"
    UNKNOWN = "UNKNOWN"


class OverrideAction(str, enum.Enum):
    OVERRIDE_APPROVE = "OVERRIDE_APPROVE"
    OVERRIDE_REJECT = "OVERRIDE_REJECT"


# ── ORM SCHEMA MODELS ──────────────────────────────────────────────────────

class SCMProvider(Base):
    """SCM Provider abstraction model."""

    __tablename__ = "scm_providers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    provider_type: Mapped[SCMType] = mapped_column(Enum(SCMType), default=SCMType.GIT)
    organization: Mapped[str] = mapped_column(String(255), default="ibm-bob-org")
    repository_name: Mapped[str] = mapped_column(String(255), default="ibm-bob-repo")
    auth_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    webhook_secret: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class RepositoryTrack(Base):
    """Source code repository tracking model."""

    __tablename__ = "repository_tracks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    provider_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    name: Mapped[str] = mapped_column(String(255), default="ibm-bob")
    default_branch: Mapped[str] = mapped_column(String(255), default="main")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class BranchTrack(Base):
    """Branch tracking model."""

    __tablename__ = "branch_tracks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id: Mapped[str] = mapped_column(String(36), index=True)
    branch_name: Mapped[str] = mapped_column(String(255), index=True)
    latest_commit_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class CommitTrack(Base):
    """Commit tracking model."""

    __tablename__ = "commit_tracks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id: Mapped[str] = mapped_column(String(36), index=True)
    commit_hash: Mapped[str] = mapped_column(String(255), index=True)
    branch_name: Mapped[str] = mapped_column(String(255), default="main")
    author: Mapped[str] = mapped_column(String(255), default="Developer")
    message: Mapped[str] = mapped_column(Text, default="Commit update")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ChangeEvent(Base):
    """Incoming Change Event (Webhook / API / Manual / Scheduled)."""

    __tablename__ = "change_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True)
    provider_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    repository_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    branch: Mapped[str] = mapped_column(String(255), default="main")
    base_commit: Mapped[str | None] = mapped_column(String(255), nullable=True)
    head_commit: Mapped[str] = mapped_column(String(255), default="HEAD")
    author: Mapped[str] = mapped_column(String(255), default="Developer")
    event_type: Mapped[ChangeEventType] = mapped_column(Enum(ChangeEventType), default=ChangeEventType.PULL_REQUEST_OPENED)
    pull_request_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ChangeAnalysis(Base):
    """Analysis of modified files, symbols, functions, APIs, and dependencies."""

    __tablename__ = "change_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    change_event_id: Mapped[str] = mapped_column(String(36), ForeignKey("change_events.id"), index=True)
    category: Mapped[ChangeCategory] = mapped_column(Enum(ChangeCategory), default=ChangeCategory.BUSINESS_LOGIC)
    files_added: Mapped[int] = mapped_column(Integer, default=0)
    files_modified: Mapped[int] = mapped_column(Integer, default=1)
    files_deleted: Mapped[int] = mapped_column(Integer, default=0)
    lines_added: Mapped[int] = mapped_column(Integer, default=5)
    lines_deleted: Mapped[int] = mapped_column(Integer, default=2)
    changed_symbols: Mapped[list[str]] = mapped_column(JSON, default=list)
    changed_functions: Mapped[list[str]] = mapped_column(JSON, default=list)
    changed_apis: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ChangeImpact(Base):
    """Downstream impact mapped via Call Graph, Data Flow, & UCKG."""

    __tablename__ = "change_impacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    change_analysis_id: Mapped[str] = mapped_column(String(36), ForeignKey("change_analyses.id"), index=True)
    affected_files: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_symbols: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_modules: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_services: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_requirements: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_tests: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ContinuousRisk(Base):
    """Calculated Continuous Risk Assessment."""

    __tablename__ = "continuous_risks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    change_event_id: Mapped[str] = mapped_column(String(36), ForeignKey("change_events.id"), index=True)
    risk_level: Mapped[ContinuousRiskLevel] = mapped_column(Enum(ContinuousRiskLevel), default=ContinuousRiskLevel.HIGH)
    risk_score: Mapped[float] = mapped_column(Float, default=7.5)
    change_size_score: Mapped[float] = mapped_column(Float, default=3.0)
    business_criticality_score: Mapped[float] = mapped_column(Float, default=8.0)
    security_sensitivity_score: Mapped[float] = mapped_column(Float, default=6.0)
    complexity_score: Mapped[float] = mapped_column(Float, default=4.0)
    historical_defect_score: Mapped[float] = mapped_column(Float, default=5.0)
    risk_reasons: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityPlan(Base):
    """Calculated Quality Execution Plan."""

    __tablename__ = "quality_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    change_event_id: Mapped[str] = mapped_column(String(36), ForeignKey("change_events.id"), index=True)
    risk_level: Mapped[ContinuousRiskLevel] = mapped_column(Enum(ContinuousRiskLevel), default=ContinuousRiskLevel.HIGH)
    analysis_depth: Mapped[str] = mapped_column(String(50), default="EXPANDED_VALIDATION")
    selected_strategy: Mapped[TestSelectionStrategy] = mapped_column(Enum(TestSelectionStrategy), default=TestSelectionStrategy.AFFECTED)
    selected_tests_count: Mapped[int] = mapped_column(Integer, default=15)
    run_static_analysis: Mapped[bool] = mapped_column(Boolean, default=True)
    run_security_analysis: Mapped[bool] = mapped_column(Boolean, default=True)
    coverage_threshold_pct: Mapped[float] = mapped_column(Float, default=80.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityPipeline(Base):
    """Master Quality Pipeline Execution Record."""

    __tablename__ = "quality_pipelines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True)
    change_event_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    status: Mapped[CIStatus] = mapped_column(Enum(CIStatus), default=CIStatus.PASSED)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    fail_fast: Mapped[bool] = mapped_column(Boolean, default=False)
    is_infrastructure_failure: Mapped[bool] = mapped_column(Boolean, default=False)


class PipelineStage(Base):
    """Individual stage inside a Quality Pipeline."""

    __tablename__ = "pipeline_stages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pipeline_id: Mapped[str] = mapped_column(String(36), ForeignKey("quality_pipelines.id"), index=True)
    stage_name: Mapped[str] = mapped_column(String(100), index=True)
    status: Mapped[PipelineStageStatus] = mapped_column(Enum(PipelineStageStatus), default=PipelineStageStatus.PASSED)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class CIJob(Base):
    """External CI Job Integration Model."""

    __tablename__ = "ci_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pipeline_id: Mapped[str] = mapped_column(String(36), ForeignKey("quality_pipelines.id"), index=True)
    provider_name: Mapped[str] = mapped_column(String(50), default="GitHub Actions")
    external_job_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[CIStatus] = mapped_column(Enum(CIStatus), default=CIStatus.PASSED)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityGate(Base):
    """Configurable Quality Gate Rule Definition."""

    __tablename__ = "quality_gates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), default="Deterministic Safety Gate")
    rule_type: Mapped[GateRuleType] = mapped_column(Enum(GateRuleType), default=GateRuleType.TEST_FAILURE)
    threshold: Mapped[float] = mapped_column(Float, default=0.0)
    action: Mapped[GateDecision] = mapped_column(Enum(GateDecision), default=GateDecision.BLOCKED)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class QualityGateResult(Base):
    """Evaluated Quality Gate Result."""

    __tablename__ = "quality_gate_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pipeline_id: Mapped[str] = mapped_column(String(36), ForeignKey("quality_pipelines.id"), index=True)
    gate_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    rule_type: Mapped[GateRuleType] = mapped_column(Enum(GateRuleType), default=GateRuleType.TEST_FAILURE)
    threshold_value: Mapped[float] = mapped_column(Float, default=0.0)
    actual_value: Mapped[float] = mapped_column(Float, default=0.0)
    decision: Mapped[GateDecision] = mapped_column(Enum(GateDecision), default=GateDecision.PASS)
    explanation: Mapped[str] = mapped_column(Text, default="All required tests passed cleanly.")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualitySnapshot(Base):
    """Quality Snapshot for historical trend tracking."""

    __tablename__ = "quality_snapshots"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id: Mapped[str] = mapped_column(String(36), index=True)
    commit_hash: Mapped[str] = mapped_column(String(255), index=True)
    branch: Mapped[str] = mapped_column(String(255), default="main")
    test_pass_rate: Mapped[float] = mapped_column(Float, default=100.0)
    code_coverage_pct: Mapped[float] = mapped_column(Float, default=85.5)
    open_defects_count: Mapped[int] = mapped_column(Integer, default=0)
    security_findings_count: Mapped[int] = mapped_column(Integer, default=0)
    overall_gate_decision: Mapped[GateDecision] = mapped_column(Enum(GateDecision), default=GateDecision.PASS)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityBaseline(Base):
    """Baseline Quality reference for regression comparison."""

    __tablename__ = "quality_baselines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id: Mapped[str] = mapped_column(String(36), index=True)
    baseline_name: Mapped[str] = mapped_column(String(255), default="main-baseline")
    commit_hash: Mapped[str] = mapped_column(String(255), default="HEAD")
    baseline_coverage_pct: Mapped[float] = mapped_column(Float, default=85.0)
    baseline_pass_rate: Mapped[float] = mapped_column(Float, default=100.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityRegression(Base):
    """Detected Quality Regression record."""

    __tablename__ = "quality_regressions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pipeline_id: Mapped[str] = mapped_column(String(36), ForeignKey("quality_pipelines.id"), index=True)
    regression_type: Mapped[str] = mapped_column(String(100), default="TEST_REGRESSION")
    previous_state: Mapped[str] = mapped_column(Text, default="PASS")
    current_state: Mapped[str] = mapped_column(Text, default="FAIL")
    details: Mapped[str] = mapped_column(Text, default="Test regression detected in PaymentService")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseQualityAssessment(Base):
    """Assessment of Release Readiness."""

    __tablename__ = "release_quality_assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True)
    release_name: Mapped[str] = mapped_column(String(255), default="v1.15.0")
    status: Mapped[ReleaseStatus] = mapped_column(Enum(ReleaseStatus), default=ReleaseStatus.READY)
    critical_defects_open: Mapped[int] = mapped_column(Integer, default=0)
    security_blockers_open: Mapped[int] = mapped_column(Integer, default=0)
    tests_passing_pct: Mapped[float] = mapped_column(Float, default=100.0)
    recommendation: Mapped[str] = mapped_column(Text, default="Release satisfies all configured quality gates.")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ScheduledQualityRun(Base):
    """Scheduled quality job run record."""

    __tablename__ = "scheduled_quality_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id: Mapped[str] = mapped_column(String(36), index=True)
    cron_schedule: Mapped[str] = mapped_column(String(100), default="0 0 * * *")
    task_type: Mapped[str] = mapped_column(String(100), default="FULL_REGRESSION")
    status: Mapped[str] = mapped_column(String(50), default="COMPLETED")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class NotificationEvent(Base):
    """Notification Event model."""

    __tablename__ = "notification_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pipeline_id: Mapped[str] = mapped_column(String(36), index=True)
    event_type: Mapped[str] = mapped_column(String(100), default="quality_gate_failed")
    channel: Mapped[str] = mapped_column(String(50), default="IN_APP")
    message: Mapped[str] = mapped_column(Text, default="Quality gate failed.")
    sent: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityOverride(Base):
    """Human Quality Gate Override model."""

    __tablename__ = "quality_overrides"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pipeline_id: Mapped[str] = mapped_column(String(36), ForeignKey("quality_pipelines.id"), index=True)
    gate_result_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    user_id: Mapped[str] = mapped_column(String(255), default="admin@ibm.com")
    action: Mapped[OverrideAction] = mapped_column(Enum(OverrideAction), default=OverrideAction.OVERRIDE_APPROVE)
    reason: Mapped[str] = mapped_column(Text, default="Approved override with documented business exception.")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class QualityAuditEvent(Base):
    """Quality Audit Event trail."""

    __tablename__ = "quality_audit_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True)
    actor: Mapped[str] = mapped_column(String(255), default="System")
    action: Mapped[str] = mapped_column(String(255), default="QUALITY_PIPELINE_EXECUTED")
    details: Mapped[str] = mapped_column(Text, default="Executed Quality Pipeline successfully.")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
