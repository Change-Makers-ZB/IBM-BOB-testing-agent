"""
SQLAlchemy ORM Models for Phase 10: QA Intelligence Engine (QAI).

Stores requirements, test cases, test suites, test steps, test scenarios,
oracles, test data requirements, boundary conditions, decision tables,
equivalence classes, state scenarios, risk scores, coverage mappings, test gaps,
qa findings, recommendations, and regression impact records.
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
class RequirementSourceType(str, Enum):
    SUPPLIED_DOCUMENT = "SUPPLIED_DOCUMENT"
    USER_INPUT = "USER_INPUT"
    JIRA = "JIRA"
    ISSUE = "ISSUE"
    TICKET = "TICKET"
    API_SPEC = "API_SPEC"
    OPENAPI = "OPENAPI"
    README = "README"
    DOCUMENTATION = "DOCUMENTATION"
    CONFIGURATION = "CONFIGURATION"
    CODE_DERIVED = "CODE_DERIVED"
    AI_DERIVED = "AI_DERIVED"
    UNKNOWN = "UNKNOWN"


class RequirementType(str, Enum):
    FUNCTIONAL = "FUNCTIONAL"
    NON_FUNCTIONAL = "NON_FUNCTIONAL"
    BUSINESS_RULE = "BUSINESS_RULE"
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"
    USABILITY = "USABILITY"
    RELIABILITY = "RELIABILITY"
    AVAILABILITY = "AVAILABILITY"
    COMPATIBILITY = "COMPATIBILITY"
    DATA_INTEGRITY = "DATA_INTEGRITY"
    API = "API"
    UI = "UI"
    WORKFLOW = "WORKFLOW"
    REGULATORY = "REGULATORY"
    UNKNOWN = "UNKNOWN"


class TraceabilityRelType(str, Enum):
    IMPLEMENTED_BY = "IMPLEMENTED_BY"
    PARTIALLY_IMPLEMENTED_BY = "PARTIALLY_IMPLEMENTED_BY"
    POTENTIALLY_IMPLEMENTED_BY = "POTENTIALLY_IMPLEMENTED_BY"
    TESTED_BY = "TESTED_BY"
    PARTIALLY_TESTED_BY = "PARTIALLY_TESTED_BY"
    NOT_TESTED = "NOT_TESTED"
    CONTRADICTED_BY = "CONTRADICTED_BY"
    RELATED_TO = "RELATED_TO"


class MappingConfidence(str, Enum):
    EXACT = "EXACT"
    STRONG = "STRONG"
    PROBABLE = "PROBABLE"
    POSSIBLE = "POSSIBLE"
    UNKNOWN = "UNKNOWN"


class TestType(str, Enum):
    UNIT = "UNIT"
    INTEGRATION = "INTEGRATION"
    SYSTEM = "SYSTEM"
    END_TO_END = "END_TO_END"
    API = "API"
    UI = "UI"
    REGRESSION = "REGRESSION"
    SMOKE = "SMOKE"
    SANITY = "SANITY"
    FUNCTIONAL = "FUNCTIONAL"
    NEGATIVE = "NEGATIVE"
    BOUNDARY = "BOUNDARY"
    ERROR_HANDLING = "ERROR_HANDLING"
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"
    COMPATIBILITY = "COMPATIBILITY"
    ACCESSIBILITY = "ACCESSIBILITY"
    DATA_INTEGRITY = "DATA_INTEGRITY"
    STATE_TRANSITION = "STATE_TRANSITION"
    EXCEPTION = "EXCEPTION"
    LOGIC = "LOGIC"
    UNKNOWN = "UNKNOWN"


class TestSource(str, Enum):
    EXISTING = "EXISTING"
    IMPORTED = "IMPORTED"
    USER_CREATED = "USER_CREATED"
    AI_GENERATED = "AI_GENERATED"
    STATIC_DERIVED = "STATIC_DERIVED"
    TEMPLATE = "TEMPLATE"


class TestCaseStatus(str, Enum):
    DRAFT = "DRAFT"
    READY = "READY"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    APPROVED = "APPROVED"
    DEPRECATED = "DEPRECATED"
    BLOCKED = "BLOCKED"
    UNKNOWN = "UNKNOWN"


class TestGapType(str, Enum):
    REQUIREMENT_UNTESTED = "REQUIREMENT_UNTESTED"
    BRANCH_UNTESTED = "BRANCH_UNTESTED"
    LOGIC_UNTESTED = "LOGIC_UNTESTED"
    ERROR_PATH_UNTESTED = "ERROR_PATH_UNTESTED"
    BOUNDARY_UNTESTED = "BOUNDARY_UNTESTED"
    STATE_TRANSITION_UNTESTED = "STATE_TRANSITION_UNTESTED"
    DATA_FLOW_UNTESTED = "DATA_FLOW_UNTESTED"
    EXCEPTION_UNTESTED = "EXCEPTION_UNTESTED"
    API_CONTRACT_UNTESTED = "API_CONTRACT_UNTESTED"
    REGRESSION_UNTESTED = "REGRESSION_UNTESTED"
    RISK_AREA_UNTESTED = "RISK_AREA_UNTESTED"
    UNKNOWN = "UNKNOWN"


class QARiskLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class TestPriorityLevel(str, Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


# ORM Models

class Requirement(Base):
    """Business, API, or system requirement."""

    __tablename__ = "qa_requirements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    repository_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    source: Mapped[str] = mapped_column(String(255), default="SYSTEM")
    source_type: Mapped[RequirementSourceType] = mapped_column(SQLEnum(RequirementSourceType), default=RequirementSourceType.CODE_DERIVED)
    requirement_type: Mapped[RequirementType] = mapped_column(SQLEnum(RequirementType), default=RequirementType.FUNCTIONAL)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="HIGH")
    category: Mapped[str] = mapped_column(String(50), default="General")
    acceptance_criteria: Mapped[List[str]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE")
    version: Mapped[str] = mapped_column(String(20), default="1.0")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    __table_args__ = (
        Index("idx_req_scan_type", "scan_id", "requirement_type"),
    )


class RequirementTrace(Base):
    """Traceability mapping (Requirement -> Code -> Logic -> Scenario -> Test)."""

    __tablename__ = "qa_requirement_traces"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    requirement_id: Mapped[str] = mapped_column(String(36), ForeignKey("qa_requirements.id", ondelete="CASCADE"), index=True)
    code_entity_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    file_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    symbol_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    logic_finding_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    test_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    relationship_type: Mapped[TraceabilityRelType] = mapped_column(SQLEnum(TraceabilityRelType), default=TraceabilityRelType.IMPLEMENTED_BY)
    confidence: Mapped[MappingConfidence] = mapped_column(SQLEnum(MappingConfidence), default=MappingConfidence.STRONG)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestSuite(Base):
    """Group of test cases."""

    __tablename__ = "qa_test_suites"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(50), default="General")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestCase(Base):
    """Discovered or generated test case."""

    __tablename__ = "qa_test_cases"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    suite_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("qa_test_suites.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    test_type: Mapped[TestType] = mapped_column(SQLEnum(TestType), default=TestType.UNIT)
    priority: Mapped[TestPriorityLevel] = mapped_column(SQLEnum(TestPriorityLevel), default=TestPriorityLevel.P1)
    risk_level: Mapped[QARiskLevel] = mapped_column(SQLEnum(QARiskLevel), default=QARiskLevel.MEDIUM)
    preconditions: Mapped[List[str]] = mapped_column(JSON, default=list)
    steps: Mapped[List[dict]] = mapped_column(JSON, default=list)
    expected_results: Mapped[List[str]] = mapped_column(JSON, default=list)
    inputs: Mapped[dict] = mapped_column(JSON, default=dict)
    target_entities: Mapped[List[str]] = mapped_column(JSON, default=list)
    requirement_ids: Mapped[List[str]] = mapped_column(JSON, default=list)
    status: Mapped[TestCaseStatus] = mapped_column(SQLEnum(TestCaseStatus), default=TestCaseStatus.READY)
    source: Mapped[TestSource] = mapped_column(SQLEnum(TestSource), default=TestSource.EXISTING)
    file_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_tc_scan_type", "scan_id", "test_type"),
    )


class TestScenario(Base):
    """High-level test scenario representation."""

    __tablename__ = "qa_test_scenarios"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    preconditions: Mapped[List[str]] = mapped_column(JSON, default=list)
    trigger: Mapped[str] = mapped_column(String(255), nullable=False)
    inputs: Mapped[dict] = mapped_column(JSON, default=dict)
    expected_behavior: Mapped[str] = mapped_column(Text, nullable=False)
    alternative_paths: Mapped[List[str]] = mapped_column(JSON, default=list)
    negative_paths: Mapped[List[str]] = mapped_column(JSON, default=list)
    boundary_conditions: Mapped[List[dict]] = mapped_column(JSON, default=list)
    related_requirements: Mapped[List[str]] = mapped_column(JSON, default=list)
    related_code: Mapped[List[str]] = mapped_column(JSON, default=list)
    related_logic: Mapped[List[str]] = mapped_column(JSON, default=list)
    risk_level: Mapped[QARiskLevel] = mapped_column(SQLEnum(QARiskLevel), default=QARiskLevel.MEDIUM)
    confidence: Mapped[float] = mapped_column(Float, default=0.9)
    status: Mapped[TestCaseStatus] = mapped_column(SQLEnum(TestCaseStatus), default=TestCaseStatus.DRAFT)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestOracle(Base):
    """Expected oracle behavior assertion."""

    __tablename__ = "qa_test_oracles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    scenario_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    test_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    oracle_type: Mapped[str] = mapped_column(String(50), default="EXPECTED_VALUE")
    expected_status: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    expected_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    expected_exception: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    expected_state: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Text] = mapped_column(Text, nullable=False)


class BoundaryCondition(Base):
    """Boundary analysis condition from Phase 8 condition constraints."""

    __tablename__ = "qa_boundary_conditions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    symbol_name: Mapped[str] = mapped_column(String(255), nullable=False)
    operator: Mapped[str] = mapped_column(String(20), nullable=False)
    threshold: Mapped[str] = mapped_column(String(100), nullable=False)
    boundary_type: Mapped[str] = mapped_column(String(50), nullable=False)  # LOWER_BOUND, UPPER_BOUND, EQUAL, etc.
    source_location: Mapped[str] = mapped_column(String(512), nullable=False)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)


class QARiskScore(Base):
    """QA risk evaluation score for a code entity or module."""

    __tablename__ = "qa_risk_scores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    entity_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    entity_name: Mapped[str] = mapped_column(String(255), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # FILE, FUNCTION, MODULE, CLASS
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0.0 to 100.0
    risk_level: Mapped[QARiskLevel] = mapped_column(SQLEnum(QARiskLevel), default=QARiskLevel.MEDIUM)
    explanation: Mapped[Text] = mapped_column(Text, nullable=False)
    factors: Mapped[dict] = mapped_column(JSON, default=dict)
    test_gap_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestGap(Base):
    """Identified QA test gap."""

    __tablename__ = "qa_test_gaps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    gap_type: Mapped[TestGapType] = mapped_column(SQLEnum(TestGapType), default=TestGapType.BRANCH_UNTESTED)
    severity: Mapped[QARiskLevel] = mapped_column(SQLEnum(QARiskLevel), default=QARiskLevel.HIGH)
    confidence: Mapped[float] = mapped_column(Float, default=0.9)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    code_entities: Mapped[List[str]] = mapped_column(JSON, default=list)
    requirement_ids: Mapped[List[str]] = mapped_column(JSON, default=list)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    recommended_scenario: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class TestCoverageMapping(Base):
    """Mapping between test case and code entity."""

    __tablename__ = "qa_test_coverage_mappings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    test_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    code_entity_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    entity_name: Mapped[str] = mapped_column(String(255), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # FILE, FUNCTION, CLASS, BRANCH, API
    mapping_type: Mapped[str] = mapped_column(String(50), default="STATIC_COVERAGE_ESTIMATE")
    confidence: Mapped[MappingConfidence] = mapped_column(SQLEnum(MappingConfidence), default=MappingConfidence.STRONG)


class RegressionImpact(Base):
    """Impact of changes on test suites."""

    __tablename__ = "qa_regression_impacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    changed_entity: Mapped[str] = mapped_column(String(255), nullable=False)
    affected_entities: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_tests: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_requirements: Mapped[List[str]] = mapped_column(JSON, default=list)
    priority: Mapped[TestPriorityLevel] = mapped_column(SQLEnum(TestPriorityLevel), default=TestPriorityLevel.P0)
    risk_level: Mapped[QARiskLevel] = mapped_column(SQLEnum(QARiskLevel), default=QARiskLevel.HIGH)
    reason: Mapped[Text] = mapped_column(Text, nullable=False)


class QAFinding(Base):
    """QA defect indicator finding."""

    __tablename__ = "qa_findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    finding_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[QARiskLevel] = mapped_column(SQLEnum(QARiskLevel), default=QARiskLevel.HIGH)
    confidence: Mapped[float] = mapped_column(Float, default=0.9)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Text] = mapped_column(Text, nullable=False)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    affected_code: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_requirement: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    recommendation: Mapped[Text] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
