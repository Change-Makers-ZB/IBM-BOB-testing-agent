"""
Phase 9 ORM Models — AI Code Reasoning Engine (ACRE).

Provides SQLAlchemy 2.0 models for sessions, requests, evidence-grounded responses,
atomic claims, evidence bundles, reasoning traces, audit logs, and metrics.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ReasoningMode(str, enum.Enum):
    EXPLAIN = "EXPLAIN"
    ANALYZE = "ANALYZE"
    TRACE = "TRACE"
    IMPACT = "IMPACT"
    COMPARE = "COMPARE"
    SUMMARIZE = "SUMMARIZE"
    INVESTIGATE = "INVESTIGATE"
    DEBUG = "DEBUG"
    ARCHITECTURE = "ARCHITECTURE"
    LOGIC = "LOGIC"
    RISK = "RISK"
    QA_PREVIEW = "QA_PREVIEW"
    QUESTION_ANSWERING = "QUESTION_ANSWERING"


class CertaintyLevel(str, enum.Enum):
    PROVEN = "PROVEN"
    STRONGLY_SUPPORTED = "STRONGLY_SUPPORTED"
    SUPPORTED = "SUPPORTED"
    POSSIBLE = "POSSIBLE"
    SPECULATIVE = "SPECULATIVE"
    UNKNOWN = "UNKNOWN"


class ClaimType(str, enum.Enum):
    FACT = "FACT"
    INFERENCE = "INFERENCE"
    HYPOTHESIS = "HYPOTHESIS"
    RECOMMENDATION = "RECOMMENDATION"
    UNKNOWN = "UNKNOWN"


class ValidationStatus(str, enum.Enum):
    VALID = "VALID"
    INVALID = "INVALID"
    UNVERIFIED = "UNVERIFIED"
    DOWNGRADED = "DOWNGRADED"


class EvidenceType(str, enum.Enum):
    SOURCE = "SOURCE"
    AST = "AST"
    SYMBOL = "SYMBOL"
    CALL_GRAPH = "CALL_GRAPH"
    CONTROL_FLOW = "CONTROL_FLOW"
    DATA_FLOW = "DATA_FLOW"
    KNOWLEDGE_GRAPH = "KNOWLEDGE_GRAPH"
    LOGIC_FINDING = "LOGIC_FINDING"
    TYPE = "TYPE"
    CONTRACT = "CONTRACT"
    DOCUMENTATION = "DOCUMENTATION"
    CONFIGURATION = "CONFIGURATION"
    TEST = "TEST"


class ReasoningSession(Base):
    """Conversational reasoning session bound to project & scan context."""

    __tablename__ = "ai_reasoning_sessions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    project_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    conversation_context: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    resolved_entities: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    previous_queries: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    requests: Mapped[list["ReasoningRequest"]] = relationship(
        "ReasoningRequest", back_populates="session", cascade="all, delete-orphan"
    )


class ReasoningRequest(Base):
    """A user AI reasoning query request."""

    __tablename__ = "ai_reasoning_requests"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    session_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("ai_reasoning_sessions.id", ondelete="CASCADE"), nullable=True, index=True
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    query: Mapped[str] = mapped_column(Text, nullable=False)
    scope: Mapped[str] = mapped_column(String(50), nullable=False, default="repository")
    mode: Mapped[str] = mapped_column(String(50), nullable=False, default=ReasoningMode.EXPLAIN.value)
    max_depth: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    constraints: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    session: Mapped["ReasoningSession | None"] = relationship(
        "ReasoningSession", back_populates="requests"
    )
    response: Mapped["ReasoningResponse | None"] = relationship(
        "ReasoningResponse", back_populates="request", cascade="all, delete-orphan", uselist=False
    )


class ReasoningResponse(Base):
    """Evidence-grounded response output."""

    __tablename__ = "ai_reasoning_responses"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    request_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("ai_reasoning_requests.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    session_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)

    answer: Mapped[str] = mapped_column(Text, nullable=False)
    certainty: Mapped[str] = mapped_column(String(50), nullable=False, default=CertaintyLevel.SUPPORTED.value)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.85)

    model: Mapped[str] = mapped_column(String(100), nullable=False, default="mock-deterministic-v1")
    model_version: Mapped[str] = mapped_column(String(50), nullable=False, default="1.0.0")
    prompt_version: Mapped[str] = mapped_column(String(50), nullable=False, default="p9-v1.0")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    request: Mapped["ReasoningRequest"] = relationship(
        "ReasoningRequest", back_populates="response"
    )
    claims: Mapped[list["ReasoningClaim"]] = relationship(
        "ReasoningClaim", back_populates="response", cascade="all, delete-orphan"
    )
    evidences: Mapped[list["ReasoningEvidence"]] = relationship(
        "ReasoningEvidence", back_populates="response", cascade="all, delete-orphan"
    )
    trace: Mapped["ReasoningTrace | None"] = relationship(
        "ReasoningTrace", back_populates="response", cascade="all, delete-orphan", uselist=False
    )


class ReasoningClaim(Base):
    """Atomic claim extracted and validated against static analysis facts."""

    __tablename__ = "ai_reasoning_claims"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    response_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("ai_reasoning_responses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    claim_type: Mapped[str] = mapped_column(String(50), nullable=False, default=ClaimType.FACT.value)
    certainty: Mapped[str] = mapped_column(String(50), nullable=False, default=CertaintyLevel.SUPPORTED.value)
    validation_status: Mapped[str] = mapped_column(String(50), nullable=False, default=ValidationStatus.VALID.value)

    evidence_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    source_locations: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    response: Mapped["ReasoningResponse"] = relationship(
        "ReasoningResponse", back_populates="claims"
    )


class ReasoningEvidence(Base):
    """Individual item of evidence bound to an AI response."""

    __tablename__ = "ai_reasoning_evidence"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    response_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("ai_reasoning_responses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evidence_type: Mapped[str] = mapped_column(String(50), nullable=False, default=EvidenceType.SOURCE.value)

    file_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    start_line: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_line: Mapped[int | None] = mapped_column(Integer, nullable=True)
    symbol_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    reference_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    provenance_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    response: Mapped["ReasoningResponse"] = relationship(
        "ReasoningResponse", back_populates="evidences"
    )


class ReasoningTrace(Base):
    """Execution / Data flow trace explanation structure."""

    __tablename__ = "ai_reasoning_traces"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    response_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("ai_reasoning_responses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    sink: Mapped[str] = mapped_column(String(255), nullable=False)
    intermediate_nodes: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    intermediate_edges: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    conditions: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.9)

    response: Mapped["ReasoningResponse"] = relationship(
        "ReasoningResponse", back_populates="trace"
    )


class ReasoningAudit(Base):
    """Audit record for reasoning performance and cost tracking."""

    __tablename__ = "ai_reasoning_audits"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    request_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    response_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(50), nullable=False)
    latency_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    claims_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    validated_claims_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rejected_claims_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class AIModelUsage(Base):
    """Aggregate AI token usage & metrics per scan."""

    __tablename__ = "ai_model_usage"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    total_requests: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    token_input: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    token_output: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_cost_usd: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    avg_latency_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    cache_hits: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    hallucination_rejections: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class AIPromptVersion(Base):
    """Prompt template versions."""

    __tablename__ = "ai_prompt_versions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    prompt_template: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class AIReasoningCache(Base):
    """Response cache to prevent redundant reasoning calls."""

    __tablename__ = "ai_reasoning_cache"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    query_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    scope: Mapped[str] = mapped_column(String(50), nullable=False)
    response_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
