"""
Phase Definition Schema & Status Enums for Universal Phase Reporting Engine.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class StatusEnum(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    PARTIALLY_COMPLETED = "PARTIALLY_COMPLETED"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    DEGRADED = "DEGRADED"


class EvidenceConfidence(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class CapabilityDefinition(BaseModel):
    id: str
    name: str
    description: str = ""
    required: bool = True
    expected_files: list[str] = Field(default_factory=list)
    expected_apis: list[str] = Field(default_factory=list)


class PhaseDefinition(BaseModel):
    phase_id: str
    phase_number: int
    name: str
    short_name: str
    description: str
    category: str
    mission: str
    capabilities: list[CapabilityDefinition] = Field(default_factory=list)
    expected_tests: list[str] = Field(default_factory=list)
    expected_artifacts: list[str] = Field(default_factory=list)
    expected_apis: list[str] = Field(default_factory=list)
    expected_models: list[str] = Field(default_factory=list)
    dependencies: list[int] = Field(default_factory=list)


class EvidenceItem(BaseModel):
    type: str  # source_file, function, class, api_endpoint, database_model, test, artifact, configuration
    path: str
    feature_id: str
    status: str = "verified"
    details: dict[str, Any] = Field(default_factory=dict)


class CapabilityStatus(BaseModel):
    capability_id: str
    name: str
    status: StatusEnum
    required: bool
    evidence_count: int = 0
    test_count: int = 0
    notes: str = ""
    evidence_items: list[EvidenceItem] = Field(default_factory=list)


class CompletionScore(BaseModel):
    overall: float = 0.0
    implementation: float = 0.0
    testing: float = 0.0
    documentation: float = 0.0
    artifacts: float = 0.0
    integration: float = 0.0
    formula_explanation: str = "Formula: (Completed Required Capabilities / Total Required Capabilities) * 100"


class CodeSummary(BaseModel):
    files_analyzed: int = 0
    files_added: int = 0
    files_modified: int = 0
    files_deleted: int = 0
    modules_created: int = 0
    classes_created: int = 0
    functions_created: int = 0
    api_endpoints_added: int = 0
    database_models_added: int = 0
    database_migrations_added: int = 0
    frontend_components_added: int = 0
    tests_added: int = 0


class TestSummary(BaseModel):
    total_tests: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    errored: int = 0
    blocked: int = 0
    pass_rate: float = 0.0
    coverage_statements: float | None = None
    coverage_branches: float | None = None
    coverage_functions: float | None = None
    coverage_lines: float | None = None
    coverage_available: bool = False
    coverage_notes: str = "Coverage calculated from test suites"
    last_execution: str | None = None
    test_suites: list[dict[str, Any]] = Field(default_factory=list)


class ApiEndpointReport(BaseModel):
    method: str
    path: str
    purpose: str
    status: StatusEnum
    authentication: bool = True
    tests: int = 0


class DatabaseReport(BaseModel):
    models: list[str] = Field(default_factory=list)
    tables: list[str] = Field(default_factory=list)
    relationships: list[str] = Field(default_factory=list)
    migrations: list[str] = Field(default_factory=list)
    schema_version: str = "1.0"


class FrontendReport(BaseModel):
    pages: list[str] = Field(default_factory=list)
    components: list[str] = Field(default_factory=list)
    routes: list[str] = Field(default_factory=list)


class ArtifactReportItem(BaseModel):
    name: str
    type: str
    created_at: str
    status: str = "Available"
    size_bytes: int = 0
    location: str
    version: str = "1.0"
    checksum_sha256: str = ""
    download_available: bool = True


class DependencyStatus(BaseModel):
    required_previous_phases: list[int] = Field(default_factory=list)
    completed_previous_phases: list[int] = Field(default_factory=list)
    blocked_by: list[int] = Field(default_factory=list)
    is_blocked: bool = False
    block_reason: str | None = None


class VerificationStatus(BaseModel):
    backend_build: bool = True
    frontend_build: bool = True
    unit_tests: bool = True
    integration_tests: bool = True
    api_validation: bool = True
    database_validation: bool = True
    security_validation: bool = True
    report_generation_validation: bool = True
    unverified_notes: list[str] = Field(default_factory=list)


class UniversalPhaseReportData(BaseModel):
    report_id: str
    project_id: str
    phase_id: str
    phase_number: int
    phase_name: str
    scan_id: str | None = None
    report_version: str = "1.0"
    schema_version: str = "1.0"
    generated_at: str
    generated_by: str = "IBM BOB Phase Reporting Engine v1.0"
    source_revision: str = "main"

    # Status & Scores
    status: StatusEnum = StatusEnum.COMPLETED
    completion: CompletionScore = Field(default_factory=CompletionScore)
    evidence_confidence: EvidenceConfidence = EvidenceConfidence.HIGH

    # Core Sections
    mission: str = ""
    executive_summary: str = ""
    what_has_been_done: list[str] = Field(default_factory=list)
    remaining_work: list[str] = Field(default_factory=list)
    known_limitations: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    # Detailed Subsystems
    capabilities: list[CapabilityStatus] = Field(default_factory=list)
    code_summary: CodeSummary = Field(default_factory=CodeSummary)
    evidence_items: list[EvidenceItem] = Field(default_factory=list)
    api_endpoints: list[ApiEndpointReport] = Field(default_factory=list)
    database: DatabaseReport = Field(default_factory=DatabaseReport)
    frontend: FrontendReport = Field(default_factory=FrontendReport)
    testing: TestSummary = Field(default_factory=TestSummary)
    artifacts: list[ArtifactReportItem] = Field(default_factory=list)
    dependencies: DependencyStatus = Field(default_factory=DependencyStatus)
    verification: VerificationStatus = Field(default_factory=VerificationStatus)

    # Phase-specific custom metrics payload
    phase_specific_data: dict[str, Any] = Field(default_factory=dict)
