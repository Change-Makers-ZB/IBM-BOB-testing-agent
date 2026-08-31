"""
SQLAlchemy ORM models for Phase 16: Release Intelligence, Deployment Risk Analysis, Production Readiness & Go/No-Go Decision Engine.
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

class ReleaseType(str, enum.Enum):
    MAJOR = "MAJOR"
    MINOR = "MINOR"
    PATCH = "PATCH"
    HOTFIX = "HOTFIX"
    EMERGENCY = "EMERGENCY"
    ROLLBACK = "ROLLBACK"
    CONFIGURATION = "CONFIGURATION"
    DATABASE_MIGRATION = "DATABASE_MIGRATION"
    INFRASTRUCTURE = "INFRASTRUCTURE"


class ReleaseLifecycleStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    ANALYZING = "ANALYZING"
    VALIDATING = "VALIDATING"
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    APPROVED = "APPROVED"
    BLOCKED = "BLOCKED"
    AUTHORIZED = "AUTHORIZED"
    DEPLOYING = "DEPLOYING"
    DEPLOYED = "DEPLOYED"
    VALIDATING_POST_DEPLOYMENT = "VALIDATING_POST_DEPLOYMENT"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    CANCELLED = "CANCELLED"


class ReadinessState(str, enum.Enum):
    READY = "READY"
    READY_WITH_WARNINGS = "READY_WITH_WARNINGS"
    NOT_READY = "NOT_READY"
    BLOCKED = "BLOCKED"
    UNKNOWN = "UNKNOWN"


class GoNoGoDecision(str, enum.Enum):
    GO = "GO"
    GO_WITH_WARNINGS = "GO_WITH_WARNINGS"
    NO_GO = "NO_GO"
    UNKNOWN = "UNKNOWN"


class RiskLevel(str, enum.Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class MigrationType(str, enum.Enum):
    SCHEMA_ADDITION = "SCHEMA_ADDITION"
    SCHEMA_MODIFICATION = "SCHEMA_MODIFICATION"
    SCHEMA_DELETION = "SCHEMA_DELETION"
    DATA_MIGRATION = "DATA_MIGRATION"
    INDEX_CHANGE = "INDEX_CHANGE"
    CONSTRAINT_CHANGE = "CONSTRAINT_CHANGE"


class MigrationSafety(str, enum.Enum):
    SAFE = "SAFE"
    BACKWARD_COMPATIBLE = "BACKWARD_COMPATIBLE"
    POTENTIALLY_DESTRUCTIVE = "POTENTIALLY_DESTRUCTIVE"
    DESTRUCTIVE = "DESTRUCTIVE"
    UNKNOWN = "UNKNOWN"


class ApiCompatibilityLevel(str, enum.Enum):
    BACKWARD_COMPATIBLE = "BACKWARD_COMPATIBLE"
    POTENTIALLY_BREAKING = "POTENTIALLY_BREAKING"
    BREAKING = "BREAKING"
    UNKNOWN = "UNKNOWN"


class RollbackState(str, enum.Enum):
    READY = "READY"
    PARTIAL = "PARTIAL"
    NOT_READY = "NOT_READY"
    UNKNOWN = "UNKNOWN"


class ApprovalRole(str, enum.Enum):
    QA = "QA"
    ENGINEERING = "ENGINEERING"
    SECURITY = "SECURITY"
    OPERATIONS = "OPERATIONS"
    RELEASE_MANAGER = "RELEASE_MANAGER"


class ChecklistStatus(str, enum.Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARN = "WARN"
    NOT_CHECKED = "NOT_CHECKED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class DeploymentStrategy(str, enum.Enum):
    ROLLING = "ROLLING"
    BLUE_GREEN = "BLUE_GREEN"
    CANARY = "CANARY"
    RECREATE = "RECREATE"
    MANUAL = "MANUAL"


class DeploymentAutomationPolicy(str, enum.Enum):
    MANUAL = "MANUAL"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    AUTOMATED_NON_PRODUCTION = "AUTOMATED_NON_PRODUCTION"
    AUTOMATED_CANARY = "AUTOMATED_CANARY"
    AUTOMATED_PRODUCTION = "AUTOMATED_PRODUCTION"


class EvidenceType(str, enum.Enum):
    TEST = "TEST"
    SECURITY = "SECURITY"
    DEFECT = "DEFECT"
    COVERAGE = "COVERAGE"
    BUILD = "BUILD"
    DATABASE = "DATABASE"
    DEPENDENCY = "DEPENDENCY"
    CONFIGURATION = "CONFIGURATION"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    OBSERVABILITY = "OBSERVABILITY"
    ROLLBACK = "ROLLBACK"
    APPROVAL = "APPROVAL"
    COMPLIANCE = "COMPLIANCE"


# ── ORM SCHEMA MODELS ──────────────────────────────────────────────────────

class Release(Base):
    """Core Release model tracking release metadata, status, risk, readiness & decision."""

    __tablename__ = "releases"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(36), index=True, default="proj-default")
    repository_id: Mapped[str] = mapped_column(String(36), index=True, default="repo-default")
    version: Mapped[str] = mapped_column(String(100), index=True, default="v1.16.0")
    tag: Mapped[str | None] = mapped_column(String(100), nullable=True)
    base_commit: Mapped[str] = mapped_column(String(255), default="HEAD~1")
    target_commit: Mapped[str] = mapped_column(String(255), default="HEAD")
    release_branch: Mapped[str] = mapped_column(String(255), default="main")
    environment: Mapped[str] = mapped_column(String(100), default="production")
    release_type: Mapped[ReleaseType] = mapped_column(Enum(ReleaseType), default=ReleaseType.MINOR)
    status: Mapped[ReleaseLifecycleStatus] = mapped_column(Enum(ReleaseLifecycleStatus), default=ReleaseLifecycleStatus.ANALYZING)
    risk_level: Mapped[RiskLevel] = mapped_column(Enum(RiskLevel), default=RiskLevel.MEDIUM)
    readiness_status: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    go_no_go: Mapped[GoNoGoDecision] = mapped_column(Enum(GoNoGoDecision), default=GoNoGoDecision.GO)
    created_by: Mapped[str] = mapped_column(String(255), default="ReleaseEngine")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class ReleaseChangeset(Base):
    """Detailed summary of commits, files, functions, APIs, dependencies, and DB migrations in release."""

    __tablename__ = "release_changesets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    commits_count: Mapped[int] = mapped_column(Integer, default=1)
    files_changed_count: Mapped[int] = mapped_column(Integer, default=3)
    functions_changed_count: Mapped[int] = mapped_column(Integer, default=5)
    apis_changed_count: Mapped[int] = mapped_column(Integer, default=1)
    db_migrations_count: Mapped[int] = mapped_column(Integer, default=0)
    dependencies_changed_count: Mapped[int] = mapped_column(Integer, default=0)
    changed_files: Mapped[list[str]] = mapped_column(JSON, default=list)
    changed_functions: Mapped[list[str]] = mapped_column(JSON, default=list)
    changed_apis: Mapped[list[str]] = mapped_column(JSON, default=list)
    api_compatibility: Mapped[ApiCompatibilityLevel] = mapped_column(Enum(ApiCompatibilityLevel), default=ApiCompatibilityLevel.BACKWARD_COMPATIBLE)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseRisk(Base):
    """Multi-factor Release Risk Assessment."""

    __tablename__ = "release_risks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    risk_level: Mapped[RiskLevel] = mapped_column(Enum(RiskLevel), default=RiskLevel.MEDIUM)
    numeric_score: Mapped[float] = mapped_column(Float, default=4.5)
    change_size_factor: Mapped[float] = mapped_column(Float, default=3.0)
    complexity_factor: Mapped[float] = mapped_column(Float, default=4.0)
    business_criticality_factor: Mapped[float] = mapped_column(Float, default=6.0)
    security_sensitivity_factor: Mapped[float] = mapped_column(Float, default=5.0)
    api_impact_factor: Mapped[float] = mapped_column(Float, default=3.0)
    db_impact_factor: Mapped[float] = mapped_column(Float, default=2.0)
    dependency_factor: Mapped[float] = mapped_column(Float, default=1.0)
    test_coverage_factor: Mapped[float] = mapped_column(Float, default=2.0)
    defect_factor: Mapped[float] = mapped_column(Float, default=0.0)
    observability_factor: Mapped[float] = mapped_column(Float, default=1.0)
    rollback_complexity_factor: Mapped[float] = mapped_column(Float, default=2.0)
    risk_reasons: Mapped[list[str]] = mapped_column(JSON, default=list)
    mitigations: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseReadiness(Base):
    """11 Readiness Pillars Evaluation."""

    __tablename__ = "release_readiness_evaluations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    overall_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    test_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    defect_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    security_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    dependency_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    database_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    configuration_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    environment_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    infrastructure_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    observability_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    rollback_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    compliance_readiness: Mapped[ReadinessState] = mapped_column(Enum(ReadinessState), default=ReadinessState.READY)
    pillar_details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseChecklist(Base):
    """Dynamic release checklist items."""

    __tablename__ = "release_checklists"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    category: Mapped[str] = mapped_column(String(100), default="Tests")
    item_name: Mapped[str] = mapped_column(String(255), default="Automated Suite Verification")
    status: Mapped[ChecklistStatus] = mapped_column(Enum(ChecklistStatus), default=ChecklistStatus.PASS)
    mandatory: Mapped[bool] = mapped_column(Boolean, default=True)
    evidence_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    owner: Mapped[str] = mapped_column(String(255), default="ReleaseEngine")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseEvidence(Base):
    """Release evidence provenance records."""

    __tablename__ = "release_evidences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    evidence_type: Mapped[EvidenceType] = mapped_column(Enum(EvidenceType), default=EvidenceType.TEST)
    title: Mapped[str] = mapped_column(String(255), default="Phase 15 Test Suite Verification")
    source: Mapped[str] = mapped_column(String(255), default="MasterQualityPipelineOrchestrator")
    commit_hash: Mapped[str] = mapped_column(String(255), default="HEAD")
    pipeline_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    scan_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    execution_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseDecision(Base):
    """Final deterministic Go/No-Go decision calculation."""

    __tablename__ = "release_decisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    decision: Mapped[GoNoGoDecision] = mapped_column(Enum(GoNoGoDecision), default=GoNoGoDecision.GO)
    blocking_conditions: Mapped[list[str]] = mapped_column(JSON, default=list)
    warnings: Mapped[list[str]] = mapped_column(JSON, default=list)
    recommendations: Mapped[list[str]] = mapped_column(JSON, default=list)
    confidence: Mapped[str] = mapped_column(String(50), default="HIGH (100% Deterministic Evidence)")
    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseApproval(Base):
    """Human approval workflow record."""

    __tablename__ = "release_approvals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    reviewer: Mapped[str] = mapped_column(String(255), default="lead.engineer@ibm.com")
    role: Mapped[ApprovalRole] = mapped_column(Enum(ApprovalRole), default=ApprovalRole.RELEASE_MANAGER)
    decision: Mapped[str] = mapped_column(String(50), default="APPROVED")
    reason: Mapped[str] = mapped_column(Text, default="All mandatory quality gates satisfied and rollback strategy verified.")
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseException(Base):
    """Time-bound governed release policy exception."""

    __tablename__ = "release_exceptions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    condition: Mapped[str] = mapped_column(String(255), default="MEDIUM_SECURITY_WARNING")
    reason: Mapped[Text] = mapped_column(Text, default="Approved non-critical warning exception for release candidate.")
    owner: Mapped[str] = mapped_column(String(255), default="security.lead@ibm.com")
    approved_by: Mapped[str] = mapped_column(String(255), default="vp.engineering@ibm.com")
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseArtifact(Base):
    """Release Artifact & Supply Chain Integrity tracking model."""

    __tablename__ = "release_artifacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    artifact_name: Mapped[str] = mapped_column(String(255), default="ibm-bob-api:v1.16.0")
    digest: Mapped[str] = mapped_column(String(255), default="sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
    build_id: Mapped[str] = mapped_column(String(255), default="build-9842")
    commit_hash: Mapped[str] = mapped_column(String(255), default="HEAD")
    dependencies_hash: Mapped[str] = mapped_column(String(255), default="dep-sha256-abcdef")
    provenance_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class DatabaseMigrationAssessment(Base):
    """Database Migration Safety & Reversibility Assessment."""

    __tablename__ = "database_migration_assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    migration_id: Mapped[str] = mapped_column(String(255), default="20260831_v16_schema")
    migration_type: Mapped[MigrationType] = mapped_column(Enum(MigrationType), default=MigrationType.SCHEMA_ADDITION)
    risk_level: Mapped[RiskLevel] = mapped_column(Enum(RiskLevel), default=RiskLevel.LOW)
    reversibility: Mapped[MigrationSafety] = mapped_column(Enum(MigrationSafety), default=MigrationSafety.SAFE)
    data_impact: Mapped[str] = mapped_column(String(255), default="NON_DESTRUCTIVE")
    estimated_duration_sec: Mapped[float] = mapped_column(Float, default=1.5)
    has_rollback_script: Mapped[bool] = mapped_column(Boolean, default=True)
    validation_status: Mapped[str] = mapped_column(String(50), default="VERIFIED")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class RollbackAssessment(Base):
    """Rollback Feasibility & Strategy Assessment."""

    __tablename__ = "rollback_assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    rollback_state: Mapped[RollbackState] = mapped_column(Enum(RollbackState), default=RollbackState.READY)
    rollback_version: Mapped[str] = mapped_column(String(100), default="v1.15.0")
    estimated_rollback_time_min: Mapped[float] = mapped_column(Float, default=3.0)
    data_rollback_impact: Mapped[str] = mapped_column(String(255), default="SAFE (Backward Compatible Database Schema)")
    steps: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class DeploymentAuthorization(Base):
    """Expiring Deployment Authorization Record."""

    __tablename__ = "deployment_authorizations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    environment: Mapped[str] = mapped_column(String(100), default="production")
    authorized_by: Mapped[str] = mapped_column(String(255), default="release.manager@ibm.com")
    reason: Mapped[str] = mapped_column(Text, default="Authorized deployment following complete Go decision.")
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)


class DeploymentHistory(Base):
    """Deployment Execution Tracking Model."""

    __tablename__ = "deployment_histories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    environment: Mapped[str] = mapped_column(String(100), default="production")
    strategy: Mapped[DeploymentStrategy] = mapped_column(Enum(DeploymentStrategy), default=DeploymentStrategy.CANARY)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    result: Mapped[str] = mapped_column(String(50), default="SUCCESS")
    rollback_occurred: Mapped[bool] = mapped_column(Boolean, default=False)
    incidents_count: Mapped[int] = mapped_column(Integer, default=0)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class PostDeploymentValidation(Base):
    """Post-deployment runtime verification metrics."""

    __tablename__ = "post_deployment_validations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    deployment_id: Mapped[str] = mapped_column(String(36), ForeignKey("deployment_histories.id"), index=True)
    health_status: Mapped[str] = mapped_column(String(50), default="HEALTHY")
    availability_pct: Mapped[float] = mapped_column(Float, default=100.0)
    error_rate_pct: Mapped[float] = mapped_column(Float, default=0.01)
    p95_latency_ms: Mapped[float] = mapped_column(Float, default=45.2)
    smoke_tests_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    critical_workflows_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    circuit_breaker_tripped: Mapped[bool] = mapped_column(Boolean, default=False)
    validated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseComparison(Base):
    """Comparative analysis between two releases."""

    __tablename__ = "release_comparisons"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    current_release_id: Mapped[str] = mapped_column(String(36), ForeignKey("releases.id"), index=True)
    previous_release_id: Mapped[str] = mapped_column(String(36), index=True)
    commits_diff_count: Mapped[int] = mapped_column(Integer, default=3)
    files_diff_count: Mapped[int] = mapped_column(Integer, default=2)
    coverage_delta_pct: Mapped[float] = mapped_column(Float, default=0.5)
    defects_delta_count: Mapped[int] = mapped_column(Integer, default=0)
    security_delta_count: Mapped[int] = mapped_column(Integer, default=0)
    diff_summary: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ReleaseAuditEvent(Base):
    """Audit Trail for release actions and decisions."""

    __tablename__ = "release_audit_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(36), index=True)
    actor: Mapped[str] = mapped_column(String(255), default="System")
    action: Mapped[str] = mapped_column(String(255), default="RELEASE_ANALYZED")
    details: Mapped[str] = mapped_column(Text, default="Release analyzed successfully.")
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
