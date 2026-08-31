"""
SQLAlchemy ORM Models for Phase 12: Secure Test Execution & Runtime Validation Engine (STERE).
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
class ExecutionJobStatus(str, Enum):
    QUEUED = "QUEUED"
    VALIDATING = "VALIDATING"
    BLOCKED = "BLOCKED"
    PREPARING = "PREPARING"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"
    INFRASTRUCTURE_ERROR = "INFRASTRUCTURE_ERROR"
    SECURITY_BLOCKED = "SECURITY_BLOCKED"
    ENVIRONMENT_ERROR = "ENVIRONMENT_ERROR"


class TestResultStatus(str, Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    XFAILED = "XFAILED"
    XPASSED = "XPASSED"
    ERROR = "ERROR"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"
    BLOCKED = "BLOCKED"
    UNKNOWN = "UNKNOWN"


class FailureClassificationType(str, Enum):
    PRODUCT_FAILURE = "PRODUCT_FAILURE"
    TEST_FAILURE = "TEST_FAILURE"
    ENVIRONMENT_FAILURE = "ENVIRONMENT_FAILURE"
    INFRASTRUCTURE_FAILURE = "INFRASTRUCTURE_FAILURE"
    UNKNOWN = "UNKNOWN"


class FailureType(str, Enum):
    ASSERTION_FAILURE = "ASSERTION_FAILURE"
    EXCEPTION = "EXCEPTION"
    TIMEOUT = "TIMEOUT"
    CRASH = "CRASH"
    COMPILE_FAILURE = "COMPILE_FAILURE"
    IMPORT_FAILURE = "IMPORT_FAILURE"
    DEPENDENCY_FAILURE = "DEPENDENCY_FAILURE"
    ENVIRONMENT_FAILURE = "ENVIRONMENT_FAILURE"
    NETWORK_FAILURE = "NETWORK_FAILURE"
    DATABASE_FAILURE = "DATABASE_FAILURE"
    CONFIGURATION_FAILURE = "CONFIGURATION_FAILURE"
    TEST_INFRASTRUCTURE_FAILURE = "TEST_INFRASTRUCTURE_FAILURE"
    UNKNOWN = "UNKNOWN"


class ExecutionMode(str, Enum):
    SINGLE_TEST = "SINGLE_TEST"
    TEST_FILE = "TEST_FILE"
    TEST_SUITE = "TEST_SUITE"
    REGRESSION = "REGRESSION"
    FULL_TEST_SUITE = "FULL_TEST_SUITE"
    AI_GENERATED_TEST = "AI_GENERATED_TEST"
    USER_APPROVED_TEST = "USER_APPROVED_TEST"


# ORM Models

class ExecutionJob(Base):
    """Core job tracking an isolated test execution run."""

    __tablename__ = "execution_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    repository_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    commit_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    test_artifact_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    execution_mode: Mapped[ExecutionMode] = mapped_column(SQLEnum(ExecutionMode), default=ExecutionMode.SINGLE_TEST)
    sandbox_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    status: Mapped[ExecutionJobStatus] = mapped_column(SQLEnum(ExecutionJobStatus), default=ExecutionJobStatus.QUEUED)
    requested_by: Mapped[str] = mapped_column(String(100), default="QA_ENGINEER")
    exit_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    resource_usage: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        Index("idx_ej_scan_status", "scan_id", "status"),
    )


class ExecutionRequest(Base):
    """Requested test execution details."""

    __tablename__ = "execution_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    target: Mapped[str] = mapped_column(String(512), nullable=False)
    execution_mode: Mapped[ExecutionMode] = mapped_column(SQLEnum(ExecutionMode), default=ExecutionMode.SINGLE_TEST)
    coverage_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    timeout_seconds: Mapped[int] = mapped_column(Integer, default=60)
    requested_by: Mapped[str] = mapped_column(String(100), default="USER")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionPolicy(Base):
    """Security & sandbox execution policy."""

    __tablename__ = "execution_policies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(100), default="DEFAULT_SANDBOX_POLICY")
    allowed_languages: Mapped[List[str]] = mapped_column(JSON, default=lambda: ["python", "typescript", "javascript", "java", "go"])
    allowed_frameworks: Mapped[List[str]] = mapped_column(JSON, default=lambda: ["pytest", "jest", "junit", "go test"])
    network_mode: Mapped[str] = mapped_column(String(50), default="DISABLED")
    filesystem_mode: Mapped[str] = mapped_column(String(50), default="READ_ONLY_WORKSPACE")
    cpu_limit: Mapped[float] = mapped_column(Float, default=2.0)
    memory_limit_mb: Mapped[int] = mapped_column(Integer, default=1024)
    execution_timeout_seconds: Mapped[int] = mapped_column(Integer, default=120)
    internet_access: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionSandbox(Base):
    """Sandbox process or container worker representation."""

    __tablename__ = "execution_sandboxes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    isolation_type: Mapped[str] = mapped_column(String(50), default="ISOLATED_PROCESS_WORKER")
    pid: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="READY")
    resource_limits: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionEnvironment(Base):
    """Runtime environment metadata."""

    __tablename__ = "execution_environments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    language: Mapped[str] = mapped_column(String(50), default="python")
    runtime_version: Mapped[str] = mapped_column(String(50), default="3.14")
    framework: Mapped[str] = mapped_column(String(50), default="pytest")
    dependencies: Mapped[List[str]] = mapped_column(JSON, default=list)
    environment_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionImage(Base):
    """Worker / container runtime image digest."""

    __tablename__ = "execution_images"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    language: Mapped[str] = mapped_column(String(50), default="python")
    version: Mapped[str] = mapped_column(String(50), default="3.14-slim")
    digest: Mapped[str] = mapped_column(String(128), nullable=False)
    security_status: Mapped[str] = mapped_column(String(50), default="VERIFIED_CLEAN")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionWorker(Base):
    """Execution worker instance tracking."""

    __tablename__ = "execution_workers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    worker_name: Mapped[str] = mapped_column(String(100), default="stere_worker_1")
    status: Mapped[str] = mapped_column(String(50), default="IDLE")
    active_job_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    last_heartbeat: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestRun(Base):
    """Aggregated test execution run summary."""

    __tablename__ = "test_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    total_tests: Mapped[int] = mapped_column(Integer, default=0)
    passed_count: Mapped[int] = mapped_column(Integer, default=0)
    failed_count: Mapped[int] = mapped_column(Integer, default=0)
    skipped_count: Mapped[int] = mapped_column(Integer, default=0)
    error_count: Mapped[int] = mapped_column(Integer, default=0)
    flaky_count: Mapped[int] = mapped_column(Integer, default=0)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    coverage_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[ExecutionJobStatus] = mapped_column(SQLEnum(ExecutionJobStatus), default=ExecutionJobStatus.COMPLETED)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestExecutionResult(Base):
    """Individual test case execution result."""

    __tablename__ = "test_execution_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    test_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[TestResultStatus] = mapped_column(SQLEnum(TestResultStatus), default=TestResultStatus.PASSED)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    failure_type: Mapped[Optional[FailureType]] = mapped_column(SQLEnum(FailureType), nullable=True)
    failure_message: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    stack_trace: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    stdout: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    stderr: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionLog(Base):
    """Captured log output line."""

    __tablename__ = "execution_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    stream: Mapped[str] = mapped_column(String(10), default="STDOUT")  # STDOUT, STDERR
    log_line: Mapped[Text] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionArtifact(Base):
    """Captured runtime execution artifact."""

    __tablename__ = "execution_artifacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    type: Mapped[str] = mapped_column(String(50), default="COVERAGE_JSON")  # COVERAGE_JSON, JUNIT_XML, STDERR_LOG
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RuntimeCoverage(Base):
    """Runtime measured code coverage."""

    __tablename__ = "runtime_coverage"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    line_coverage_pct: Mapped[float] = mapped_column(Float, default=0.0)
    branch_coverage_pct: Mapped[float] = mapped_column(Float, default=0.0)
    covered_lines: Mapped[List[int]] = mapped_column(JSON, default=list)
    uncovered_lines: Mapped[List[int]] = mapped_column(JSON, default=list)
    tool: Mapped[str] = mapped_column(String(50), default="coverage.py")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FailureAnalysis(Base):
    """Root-cause analysis for failed tests."""

    __tablename__ = "failure_analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    execution_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    test_result_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    classification: Mapped[FailureClassificationType] = mapped_column(SQLEnum(FailureClassificationType), default=FailureClassificationType.PRODUCT_FAILURE)
    root_cause_summary: Mapped[Text] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.85)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    recommendation: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class FlakyTestRecord(Base):
    """Flakiness tracking for non-deterministic tests."""

    __tablename__ = "flaky_test_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    execution_count: Mapped[int] = mapped_column(Integer, default=1)
    pass_count: Mapped[int] = mapped_column(Integer, default=0)
    fail_count: Mapped[int] = mapped_column(Integer, default=0)
    flakiness_score: Mapped[float] = mapped_column(Float, default=0.0)
    is_flaky: Mapped[bool] = mapped_column(Boolean, default=False)
    failure_patterns: Mapped[List[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionRegression(Base):
    """Regression detection record."""

    __tablename__ = "execution_regressions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    previous_status: Mapped[TestResultStatus] = mapped_column(SQLEnum(TestResultStatus), default=TestResultStatus.PASSED)
    current_status: Mapped[TestResultStatus] = mapped_column(SQLEnum(TestResultStatus), default=TestResultStatus.FAILED)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class PerformanceResult(Base):
    """Test timing benchmark performance metrics."""

    __tablename__ = "performance_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    test_name: Mapped[str] = mapped_column(String(255), nullable=False)
    duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    memory_peak_mb: Mapped[float] = mapped_column(Float, default=0.0)
    is_performance_regression: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class ExecutionMetrics(Base):
    """Aggregate scan execution telemetry."""

    __tablename__ = "execution_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    total_runs: Mapped[int] = mapped_column(Integer, default=0)
    total_passed: Mapped[int] = mapped_column(Integer, default=0)
    total_failed: Mapped[int] = mapped_column(Integer, default=0)
    total_flaky: Mapped[int] = mapped_column(Integer, default=0)
    avg_duration_ms: Mapped[float] = mapped_column(Float, default=0.0)
    overall_coverage_pct: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
