"""
SQLAlchemy ORM Models for Phase 14: Intelligent Code Repair & Autonomous Fix Validation Engine (ICRE).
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
class RepairStatus(str, Enum):
    DRAFT = "DRAFT"
    ANALYZING = "ANALYZING"
    GENERATING = "GENERATING"
    GENERATED = "GENERATED"
    VALIDATING = "VALIDATING"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    APPLIED_TO_WORKSPACE = "APPLIED_TO_WORKSPACE"
    READY_FOR_MERGE = "READY_FOR_MERGE"
    MERGED = "MERGED"
    REVERTED = "REVERTED"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


class RepairType(str, Enum):
    LOGIC_FIX = "LOGIC_FIX"
    VALIDATION_FIX = "VALIDATION_FIX"
    NULL_HANDLING_FIX = "NULL_HANDLING_FIX"
    ERROR_HANDLING_FIX = "ERROR_HANDLING_FIX"
    STATE_FIX = "STATE_FIX"
    API_CONTRACT_FIX = "API_CONTRACT_FIX"
    DATA_INTEGRITY_FIX = "DATA_INTEGRITY_FIX"
    SECURITY_FIX = "SECURITY_FIX"
    PERFORMANCE_FIX = "PERFORMANCE_FIX"
    CONCURRENCY_FIX = "CONCURRENCY_FIX"
    CONFIGURATION_FIX = "CONFIGURATION_FIX"
    DEPENDENCY_FIX = "DEPENDENCY_FIX"
    TEST_FIX = "TEST_FIX"
    UNKNOWN = "UNKNOWN"


class PatchStrategy(str, Enum):
    MINIMAL_CHANGE = "MINIMAL_CHANGE"
    LOCAL_REFACTOR = "LOCAL_REFACTOR"
    VALIDATION_CHANGE = "VALIDATION_CHANGE"
    ERROR_HANDLING_CHANGE = "ERROR_HANDLING_CHANGE"
    STATE_TRANSITION_CHANGE = "STATE_TRANSITION_CHANGE"
    DEPENDENCY_CHANGE = "DEPENDENCY_CHANGE"
    CONFIGURATION_CHANGE = "CONFIGURATION_CHANGE"
    TEST_CHANGE = "TEST_CHANGE"
    UNKNOWN = "UNKNOWN"


class RepairRiskLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class RepairConfidenceLevel(str, Enum):
    VERY_HIGH = "VERY_HIGH"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


# ORM Models

class RepairArtifact(Base):
    """Primary Repair entity."""

    __tablename__ = "repairs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    repository_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    root_cause_analysis_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    execution_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    base_commit: Mapped[str] = mapped_column(String(64), default="HEAD")
    workspace_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    status: Mapped[RepairStatus] = mapped_column(SQLEnum(RepairStatus), default=RepairStatus.DRAFT)
    repair_type: Mapped[RepairType] = mapped_column(SQLEnum(RepairType), default=RepairType.LOGIC_FIX)
    confidence: Mapped[RepairConfidenceLevel] = mapped_column(
        SQLEnum(RepairConfidenceLevel), default=RepairConfidenceLevel.HIGH
    )
    risk_level: Mapped[RepairRiskLevel] = mapped_column(
        SQLEnum(RepairRiskLevel), default=RepairRiskLevel.LOW
    )
    risk_score: Mapped[float] = mapped_column(Float, default=2.5)

    files_changed: Mapped[int] = mapped_column(Integer, default=1)
    lines_added: Mapped[int] = mapped_column(Integer, default=2)
    lines_removed: Mapped[int] = mapped_column(Integer, default=1)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_repair_scan_status", "scan_id", "status"),
        Index("idx_repair_defect_status", "defect_id", "status"),
    )


class RepairHypothesis(Base):
    """Diagnosis-to-fix hypothesis mapping."""

    __tablename__ = "repair_hypotheses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repair_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    defect_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    affected_code: Mapped[str] = mapped_column(String(512), nullable=False)
    expected_behavior: Mapped[Text] = mapped_column(Text, nullable=False)
    proposed_change: Mapped[Text] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.88)
    risk_level: Mapped[RepairRiskLevel] = mapped_column(SQLEnum(RepairRiskLevel), default=RepairRiskLevel.LOW)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairWorkspace(Base):
    """Isolated sandbox workspace for candidate patch validation."""

    __tablename__ = "repair_workspaces"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    base_commit: Mapped[str] = mapped_column(String(64), default="HEAD")
    branch: Mapped[str] = mapped_column(String(100), default="icre-patch-isolated")
    path: Mapped[str] = mapped_column(String(512), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class RepairCandidate(Base):
    """Candidate patch variant entity."""

    __tablename__ = "repair_candidates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repair_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    workspace_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    strategy: Mapped[PatchStrategy] = mapped_column(SQLEnum(PatchStrategy), default=PatchStrategy.MINIMAL_CHANGE)
    confidence: Mapped[float] = mapped_column(Float, default=0.90)
    risk_score: Mapped[float] = mapped_column(Float, default=1.5)

    validation_status: Mapped[str] = mapped_column(String(50), default="VALIDATION_PASSED")
    test_status: Mapped[str] = mapped_column(String(50), default="TESTS_PASSED")
    coverage_delta: Mapped[float] = mapped_column(Float, default=0.0)
    ranking_score: Mapped[float] = mapped_column(Float, default=95.0)

    patch_diff: Mapped[Text] = mapped_column(Text, nullable=False)
    explanation: Mapped[Text] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairPatch(Base):
    """Machine-readable patch payload."""

    __tablename__ = "repair_patches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    diff_text: Mapped[Text] = mapped_column(Text, nullable=False)
    before_snapshot: Mapped[Text] = mapped_column(Text, nullable=False)
    after_snapshot: Mapped[Text] = mapped_column(Text, nullable=False)
    explanation: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairPatchFile(Base):
    """Single file diff detail."""

    __tablename__ = "repair_patch_files"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    lines_added: Mapped[int] = mapped_column(Integer, default=1)
    lines_removed: Mapped[int] = mapped_column(Integer, default=1)


class RepairValidation(Base):
    """Multi-stage validation status."""

    __tablename__ = "repair_validations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    syntax_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    symbol_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    build_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    targeted_tests_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    regression_tests_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    security_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    overall_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairValidationResult(Base):
    """Specific check execution record."""

    __tablename__ = "repair_validation_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    validation_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    check_type: Mapped[str] = mapped_column(String(50), nullable=False)  # SYNTAX, SYMBOL, BUILD, TEST, SECURITY
    status: Mapped[str] = mapped_column(String(20), default="PASS")
    details: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairValidationComparison(Base):
    """Before vs after regression comparison metrics."""

    __tablename__ = "repair_validation_comparisons"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    tests_fixed: Mapped[int] = mapped_column(Integer, default=1)
    tests_broken: Mapped[int] = mapped_column(Integer, default=0)
    new_failures: Mapped[int] = mapped_column(Integer, default=0)
    coverage_before: Mapped[float] = mapped_column(Float, default=85.0)
    coverage_after: Mapped[float] = mapped_column(Float, default=85.5)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairReview(Base):
    """Human review & approval audit record."""

    __tablename__ = "repair_reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repair_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    candidate_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # APPROVE, REJECT, REQUEST_CHANGES
    reviewed_by: Mapped[str] = mapped_column(String(100), default="LEAD_ARCHITECT")
    comments: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairComment(Base):
    """Discussion comment thread."""

    __tablename__ = "repair_comments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repair_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    author: Mapped[str] = mapped_column(String(100), default="DEVELOPER")
    comment_text: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairRiskAssessment(Base):
    """Multi-dimensional patch risk score."""

    __tablename__ = "repair_risk_assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    impact_scope: Mapped[str] = mapped_column(String(50), default="LOCALIZED")
    complexity_score: Mapped[float] = mapped_column(Float, default=1.2)
    security_risk: Mapped[str] = mapped_column(String(20), default="LOW")
    regression_risk: Mapped[str] = mapped_column(String(20), default="LOW")
    overall_risk_score: Mapped[float] = mapped_column(Float, default=1.5)


class RepairSecurityResult(Base):
    """Security scan validation."""

    __tablename__ = "repair_security_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    secret_leakage_detected: Mapped[bool] = mapped_column(Boolean, default=False)
    unsafe_api_detected: Mapped[bool] = mapped_column(Boolean, default=False)
    security_passed: Mapped[bool] = mapped_column(Boolean, default=True)


class RepairCoverageResult(Base):
    """Coverage delta analysis."""

    __tablename__ = "repair_coverage_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    coverage_before: Mapped[float] = mapped_column(Float, default=85.0)
    coverage_after: Mapped[float] = mapped_column(Float, default=85.5)
    coverage_delta: Mapped[float] = mapped_column(Float, default=0.5)


class RepairRegressionResult(Base):
    """Regression test suite execution results."""

    __tablename__ = "repair_regression_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    total_regression_tests: Mapped[int] = mapped_column(Integer, default=230)
    passed_tests: Mapped[int] = mapped_column(Integer, default=230)
    failed_tests: Mapped[int] = mapped_column(Integer, default=0)
    regression_passed: Mapped[bool] = mapped_column(Boolean, default=True)


class RepairVersion(Base):
    """Revision tracking for iterative regeneration."""

    __tablename__ = "repair_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repair_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    prompt_version: Mapped[str] = mapped_column(String(50), default="icre-v1.4")
    model_name: Mapped[str] = mapped_column(String(100), default="BOB-CodeRepair-v1")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairTimeline(Base):
    """Lifecycle event sequence."""

    __tablename__ = "repair_timelines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repair_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)  # GENERATED, VALIDATED, REVIEWED, APPROVED
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RepairMetrics(Base):
    """Scan repair metrics telemetry."""

    __tablename__ = "repair_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    total_repairs: Mapped[int] = mapped_column(Integer, default=0)
    candidates_count: Mapped[int] = mapped_column(Integer, default=0)
    validations_passed: Mapped[int] = mapped_column(Integer, default=0)
    review_required_count: Mapped[int] = mapped_column(Integer, default=0)
    approved_count: Mapped[int] = mapped_column(Integer, default=0)
    rejected_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
