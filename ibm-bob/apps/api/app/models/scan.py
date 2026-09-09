"""
Scan ORM model.

A Scan represents a single analysis run for a Repository.
It tracks overall status, current pipeline stage, and progress.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ScanStatus(str, Enum):
    """Lifecycle statuses for a scan."""

    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScanStage(str, Enum):
    """Pipeline stages for Phase 1 ingestion."""

    INGEST = "ingest"
    CLASSIFY = "classify"
    LANGUAGE_DETECTION = "language_detection"
    MANIFEST_GENERATION = "manifest_generation"
    PERSIST_RESULTS = "persist_results"

    # Future stages (Phase 2+) — declared here so the enum is ready
    AST_PARSE = "ast_parse"
    SYMBOL_INDEX = "symbol_index"
    DEPENDENCY_GRAPH = "dependency_graph"
    CALL_GRAPH = "call_graph"
    CFG = "cfg"
    DATA_FLOW = "data_flow"
    KNOWLEDGE_GRAPH = "knowledge_graph"
    LOGIC_ANALYSIS = "logic_analysis"
    AI_REASONING = "ai_reasoning"
    QA_INTELLIGENCE = "qa_intelligence"
    TEST_GENERATION = "test_generation"
    TEST_EXECUTION = "test_execution"


class Scan(Base):
    """SQLAlchemy model for a repository scan run."""

    __tablename__ = "scans"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    repository_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=ScanStatus.QUEUED.value,
        index=True,
    )
    current_stage: Mapped[str | None] = mapped_column(String(100), nullable=True)
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0)  # 0–100
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    manifest: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    scan_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    repository: Mapped[Repository] = relationship("Repository", back_populates="scans")  # noqa: F821
    file_records: Mapped[list[FileRecord]] = relationship(  # noqa: F821
        "FileRecord",
        back_populates="scan",
        cascade="all, delete-orphan",
    )
    analysis_jobs: Mapped[list[AnalysisJob]] = relationship(  # noqa: F821
        "AnalysisJob",
        back_populates="scan",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Scan id={self.id} status={self.status} stage={self.current_stage}>"
