"""
Phase 8: Logic Intelligence & Program Behavior Analysis Engine ORM Models.

Defines persistence schema for logic findings, rules, conditions, path facts,
contracts, state machines, resources, and scan execution metrics.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class FindingStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    PROBABLE = "PROBABLE"
    POSSIBLE = "POSSIBLE"
    HEURISTIC = "HEURISTIC"
    INFORMATIONAL = "INFORMATIONAL"
    UNSUPPORTED = "UNSUPPORTED"
    FALSE_POSITIVE = "FALSE_POSITIVE"
    SUPPRESSED = "SUPPRESSED"


class FindingSeverity(str, Enum):
    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class LogicCategory(str, Enum):
    REACHABILITY = "REACHABILITY"
    CONDITION = "CONDITION"
    BRANCHING = "BRANCHING"
    LOOP = "LOOP"
    STATE = "STATE"
    VALIDATION = "VALIDATION"
    ERROR_HANDLING = "ERROR_HANDLING"
    EXCEPTION = "EXCEPTION"
    RETURN_FLOW = "RETURN_FLOW"
    NULLABILITY = "NULLABILITY"
    RESOURCE_LIFECYCLE = "RESOURCE_LIFECYCLE"
    DATA_DEPENDENCY = "DATA_DEPENDENCY"
    CONTROL_DEPENDENCY = "CONTROL_DEPENDENCY"
    CONTRACT = "CONTRACT"
    INVARIANT = "INVARIANT"
    REDUNDANCY = "REDUNDANCY"
    CONTRADICTION = "CONTRADICTION"
    DUPLICATION = "DUPLICATION"
    COMPLETENESS = "COMPLETENESS"
    CONSISTENCY = "CONSISTENCY"
    TERMINATION = "TERMINATION"
    BUSINESS_LOGIC = "BUSINESS_LOGIC"
    UNKNOWN = "UNKNOWN"


class LogicFinding(Base):
    """SQLAlchemy model for a static logic analysis finding."""

    __tablename__ = "logic_findings"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True, index=True)
    repository_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True, index=True)
    file_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True, index=True)
    symbol_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True, index=True)
    function_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True, index=True)
    cfg_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True, index=True)
    block_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True)

    rule_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    finding_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True, default=LogicCategory.UNKNOWN.value)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True, default=FindingSeverity.MEDIUM.value)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0, index=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, index=True, default=FindingStatus.CONFIRMED.value)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    source_location: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    fingerprint: Mapped[str] = mapped_column(String(128), nullable=False, index=True)

    related_nodes: Mapped[list | None] = mapped_column(JSON, nullable=True)
    related_edges: Mapped[list | None] = mapped_column(JSON, nullable=True)
    evidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    conditions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    path: Mapped[list | None] = mapped_column(JSON, nullable=True)
    phase_origins: Mapped[list | None] = mapped_column(JSON, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<LogicFinding id={self.id} type={self.finding_type} severity={self.severity} status={self.status}>"


class LogicRuleModel(Base):
    """SQLAlchemy model for a Logic Analysis Rule configuration."""

    __tablename__ = "logic_rules"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    rule_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    rule_name: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default=FindingSeverity.MEDIUM.value)
    confidence_strategy: Mapped[str] = mapped_column(String(50), nullable=False, default="DETERMINISTIC")
    detector: Mapped[str] = mapped_column(String(150), nullable=False)
    version: Mapped[str] = mapped_column(String(20), nullable=False, default="1.0.0")
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LogicalConditionModel(Base):
    """SQLAlchemy model for normalized logical conditions."""

    __tablename__ = "logic_conditions"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    expression: Mapped[str] = mapped_column(Text, nullable=False)
    operator: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    operands: Mapped[list | None] = mapped_column(JSON, nullable=True)
    source_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    source_location: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    normalized_form: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(50), nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PathFactModel(Base):
    """SQLAlchemy model for branch path assumptions."""

    __tablename__ = "logic_path_facts"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    symbol_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    condition: Mapped[str] = mapped_column(Text, nullable=False)
    polarity: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    source_branch: Mapped[str | None] = mapped_column(String(100), nullable=True)
    scope_blocks: Mapped[list | None] = mapped_column(JSON, nullable=True)
    valid_until: Mapped[str | None] = mapped_column(String(100), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)


class ProgramContractModel(Base):
    """SQLAlchemy model for program preconditions, postconditions, and invariants."""

    __tablename__ = "logic_contracts"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    symbol_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    preconditions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    postconditions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    invariants: Mapped[list | None] = mapped_column(JSON, nullable=True)
    exceptions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    side_effects: Mapped[list | None] = mapped_column(JSON, nullable=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="STATIC_INFERENCE")
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)


class ValidationRuleModel(Base):
    """SQLAlchemy model for input and state validation rules."""

    __tablename__ = "logic_validation_rules"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    input_symbol: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    condition: Mapped[str] = mapped_column(Text, nullable=False)
    validation_type: Mapped[str] = mapped_column(String(50), nullable=False)
    scope: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_location: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)


class StateMachineModel(Base):
    """SQLAlchemy model for program state machine models."""

    __tablename__ = "logic_state_machines"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    states: Mapped[list] = mapped_column(JSON, nullable=False)
    transitions: Mapped[list] = mapped_column(JSON, nullable=False)
    initial_states: Mapped[list | None] = mapped_column(JSON, nullable=True)
    terminal_states: Mapped[list | None] = mapped_column(JSON, nullable=True)
    invalid_transitions: Mapped[list | None] = mapped_column(JSON, nullable=True)


class ResourceContractModel(Base):
    """SQLAlchemy model for resource open/use/close lifecycle rules."""

    __tablename__ = "logic_resource_contracts"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    acquire_operations: Mapped[list] = mapped_column(JSON, nullable=False)
    use_operations: Mapped[list | None] = mapped_column(JSON, nullable=True)
    release_operations: Mapped[list] = mapped_column(JSON, nullable=False)
    exception_rules: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    scope_rules: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class LogicAnalysisMetricsModel(Base):
    """SQLAlchemy model for aggregate scan logic analysis metrics."""

    __tablename__ = "logic_analysis_metrics"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    total_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    critical_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    high_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    medium_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    low_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    info_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    confirmed_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    probable_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    possible_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    heuristic_findings: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    metrics_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
