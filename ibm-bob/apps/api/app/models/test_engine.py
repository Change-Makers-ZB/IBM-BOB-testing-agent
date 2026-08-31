"""
SQLAlchemy ORM Models for Phase 11: Intelligent Test Engine (ITE).

Stores test artifacts, test designs, test data records, test oracles, executable code artifacts,
API test artifacts, mock requirements, test smells, test reviews, test staleness records,
and test generation request telemetry.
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
class TestArtifactType(str, Enum):
    SCENARIO = "SCENARIO"
    TEST_CASE = "TEST_CASE"
    TEST_SKELETON = "TEST_SKELETON"
    TEST_CODE = "TEST_CODE"
    REGRESSION_TEST = "REGRESSION_TEST"
    UNIT_TEST = "UNIT_TEST"
    INTEGRATION_TEST = "INTEGRATION_TEST"
    API_TEST = "API_TEST"
    UI_TEST = "UI_TEST"
    PROPERTY_TEST = "PROPERTY_TEST"
    FUZZ_TEST = "FUZZ_TEST"
    STATE_TEST = "STATE_TEST"
    NEGATIVE_TEST = "NEGATIVE_TEST"
    BOUNDARY_TEST = "BOUNDARY_TEST"
    UNKNOWN = "UNKNOWN"


class TestGenerationStatus(str, Enum):
    DRAFT = "DRAFT"
    GENERATING = "GENERATING"
    GENERATED = "GENERATED"
    VALIDATING = "VALIDATING"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    READY_FOR_EXECUTION = "READY_FOR_EXECUTION"
    EXECUTED = "EXECUTED"
    FAILED_VALIDATION = "FAILED_VALIDATION"


class TestGenerationMethod(str, Enum):
    STATIC_DERIVED = "STATIC_DERIVED"
    AI_GENERATED = "AI_GENERATED"
    TEMPLATE_GENERATED = "TEMPLATE_GENERATED"
    HYBRID = "HYBRID"
    USER_AUTHORED = "USER_AUTHORED"


class TestStalenessStatus(str, Enum):
    CURRENT = "CURRENT"
    STALE = "STALE"
    INVALIDATED = "INVALIDATED"
    UNKNOWN = "UNKNOWN"


class OracleType(str, Enum):
    RETURN_VALUE = "RETURN_VALUE"
    EXCEPTION = "EXCEPTION"
    STATE = "STATE"
    DATABASE = "DATABASE"
    API_RESPONSE = "API_RESPONSE"
    FILE_OUTPUT = "FILE_OUTPUT"
    EVENT = "EVENT"
    MESSAGE = "MESSAGE"
    SIDE_EFFECT = "SIDE_EFFECT"
    INVARIANT = "INVARIANT"


class TestSmellSeverity(str, Enum):
    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# ORM Models

class TestArtifact(Base):
    """Core Phase 11 test artifact representation."""

    __tablename__ = "test_artifacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    repository_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    type: Mapped[TestArtifactType] = mapped_column(SQLEnum(TestArtifactType), default=TestArtifactType.TEST_CASE)
    language: Mapped[str] = mapped_column(String(50), default="python")
    framework: Mapped[str] = mapped_column(String(50), default="pytest")
    file_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    target_symbol: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)
    target_file: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    content: Mapped[Text] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(20), default="1.0")
    status: Mapped[TestGenerationStatus] = mapped_column(SQLEnum(TestGenerationStatus), default=TestGenerationStatus.DRAFT)
    generation_method: Mapped[TestGenerationMethod] = mapped_column(SQLEnum(TestGenerationMethod), default=TestGenerationMethod.AI_GENERATED)
    confidence: Mapped[float] = mapped_column(Float, default=0.90)
    risk: Mapped[str] = mapped_column(String(50), default="MEDIUM")
    evidence_fingerprint: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_ta_scan_status", "scan_id", "status"),
        Index("idx_ta_scan_type", "scan_id", "type"),
    )


class TestDesign(Base):
    """Structured test design specification."""

    __tablename__ = "test_designs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("test_artifacts.id", ondelete="CASCADE"), nullable=True)
    target_name: Mapped[str] = mapped_column(String(255), nullable=False)
    objective: Mapped[Text] = mapped_column(Text, nullable=False)
    test_type: Mapped[TestArtifactType] = mapped_column(SQLEnum(TestArtifactType), default=TestArtifactType.UNIT_TEST)
    input_classes: Mapped[List[str]] = mapped_column(JSON, default=list)
    preconditions: Mapped[List[str]] = mapped_column(JSON, default=list)
    execution_path: Mapped[List[str]] = mapped_column(JSON, default=list)
    expected_result: Mapped[Text] = mapped_column(Text, nullable=False)
    oracle_summary: Mapped[Text] = mapped_column(Text, nullable=False)
    cleanup_steps: Mapped[List[str]] = mapped_column(JSON, default=list)
    dependencies: Mapped[List[str]] = mapped_column(JSON, default=list)
    risk_level: Mapped[str] = mapped_column(String(50), default="MEDIUM")
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestDataRecord(Base):
    """Generated test input data & equivalence partitions."""

    __tablename__ = "generated_test_data"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    design_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    param_name: Mapped[str] = mapped_column(String(100), nullable=False)
    data_type: Mapped[str] = mapped_column(String(50), default="STRING")
    value_json: Mapped[Any] = mapped_column(JSON, nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="VALID")  # VALID, INVALID, BOUNDARY, NULL
    equivalence_class: Mapped[str] = mapped_column(String(100), default="VALID_CLASS")
    reason: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestOracleModel(Base):
    """Expected verifiable oracle assertion."""

    __tablename__ = "generated_test_oracles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    oracle_type: Mapped[OracleType] = mapped_column(SQLEnum(OracleType), default=OracleType.RETURN_VALUE)
    target_symbol: Mapped[str] = mapped_column(String(255), nullable=False)
    expected_value: Mapped[Text] = mapped_column(Text, nullable=False)
    assertion_expression: Mapped[Text] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.95)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestCodeArtifact(Base):
    """Formatted executable code artifact matching target project conventions."""

    __tablename__ = "test_code_artifacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), ForeignKey("test_artifacts.id", ondelete="CASCADE"), index=True)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    code_content: Mapped[Text] = mapped_column(Text, nullable=False)
    syntax_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    symbols_resolved: Mapped[bool] = mapped_column(Boolean, default=True)
    framework_valid: Mapped[bool] = mapped_column(Boolean, default=True)
    security_clean: Mapped[bool] = mapped_column(Boolean, default=True)
    validation_issues: Mapped[List[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class APITestArtifact(Base):
    """Structured REST API test payload and contract assertions."""

    __tablename__ = "api_test_artifacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), ForeignKey("test_artifacts.id", ondelete="CASCADE"), index=True)
    http_method: Mapped[str] = mapped_column(String(10), default="GET")
    endpoint_url: Mapped[str] = mapped_column(String(512), nullable=False)
    headers: Mapped[dict] = mapped_column(JSON, default=dict)
    path_parameters: Mapped[dict] = mapped_column(JSON, default=dict)
    query_parameters: Mapped[dict] = mapped_column(JSON, default=dict)
    request_body: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    expected_status_code: Mapped[int] = mapped_column(Integer, default=200)
    expected_response_schema: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    side_effect_assertions: Mapped[List[str]] = mapped_column(JSON, default=list)


class MockRequirement(Base):
    """Specification for dependency mocking."""

    __tablename__ = "mock_requirements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    dependency_name: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[Text] = mapped_column(Text, nullable=False)
    expected_calls: Mapped[int] = mapped_column(Integer, default=1)
    arguments: Mapped[List[Any]] = mapped_column(JSON, default=list)
    return_value_json: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)
    exception_raised: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)


class TestSmell(Base):
    """Identified test quality smell."""

    __tablename__ = "test_smells"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    smell_type: Mapped[str] = mapped_column(String(100), nullable=False)  # WEAK_ASSERTION, OVER_MOCKING, MISSING_ASSERTION
    severity: Mapped[TestSmellSeverity] = mapped_column(SQLEnum(TestSmellSeverity), default=TestSmellSeverity.MEDIUM)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    recommendation: Mapped[Text] = mapped_column(Text, nullable=False)


class TestReview(Base):
    """Audit log for human review and approval."""

    __tablename__ = "test_reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), ForeignKey("test_artifacts.id", ondelete="CASCADE"), index=True)
    reviewer_id: Mapped[str] = mapped_column(String(100), default="SYSTEM_QA_LEAD")
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # APPROVE, REJECT, REQUEST_CHANGES
    comments: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    modified_content: Mapped[Optional[Text]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestStalenessRecord(Base):
    """Staleness tracking record."""

    __tablename__ = "test_staleness"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), ForeignKey("test_artifacts.id", ondelete="CASCADE"), index=True)
    staleness_status: Mapped[TestStalenessStatus] = mapped_column(SQLEnum(TestStalenessStatus), default=TestStalenessStatus.CURRENT)
    previous_fingerprint: Mapped[str] = mapped_column(String(128), nullable=False)
    current_fingerprint: Mapped[str] = mapped_column(String(128), nullable=False)
    reason: Mapped[Text] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestGenerationRequest(Base):
    """Audit log of test generation requests."""

    __tablename__ = "test_generation_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    target_entity: Mapped[str] = mapped_column(String(255), nullable=False)
    requested_mode: Mapped[str] = mapped_column(String(50), nullable=False)
    generation_method: Mapped[TestGenerationMethod] = mapped_column(SQLEnum(TestGenerationMethod), default=TestGenerationMethod.AI_GENERATED)
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestGenerationMetrics(Base):
    """Telemetry and performance metrics for test generation runs."""

    __tablename__ = "test_generation_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    total_generated: Mapped[int] = mapped_column(Integer, default=0)
    syntax_valid_count: Mapped[int] = mapped_column(Integer, default=0)
    security_clean_count: Mapped[int] = mapped_column(Integer, default=0)
    quality_score: Mapped[float] = mapped_column(Float, default=100.0)
    total_latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

