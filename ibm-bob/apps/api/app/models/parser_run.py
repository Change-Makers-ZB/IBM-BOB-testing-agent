"""
ParserRun ORM model.

One ParserRun row per (file, scan) combination. Tracks the outcome of
parsing a single file: status, timing, parser version, and grammar version.
All AST nodes, diagnostics, entities, and metrics FK to this record.
"""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ParserRun(Base):
    """SQLAlchemy model for a single file parse execution."""

    __tablename__ = "parser_runs"

    id: Mapped[str] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    file_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("file_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    scan_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Parser identity
    language: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    parser_name: Mapped[str] = mapped_column(String(200), nullable=False)
    parser_version: Mapped[str] = mapped_column(String(50), nullable=False)
    grammar_version: Mapped[str] = mapped_column(String(50), nullable=False)
    engine_version: Mapped[str] = mapped_column(String(50), nullable=False)

    # Outcome
    status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Timing
    parse_duration_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    normalization_duration_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    # Counts
    ast_node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    named_node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Timestamps
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    ast_nodes: Mapped[list["ASTNode"]] = relationship(  # noqa: F821
        "ASTNode", back_populates="parser_run", cascade="all, delete-orphan"
    )
    diagnostics: Mapped[list["ASTDiagnostic"]] = relationship(  # noqa: F821
        "ASTDiagnostic", back_populates="parser_run", cascade="all, delete-orphan"
    )
    entities: Mapped[list["ProgramEntity"]] = relationship(  # noqa: F821
        "ProgramEntity", back_populates="parser_run", cascade="all, delete-orphan"
    )
    metric: Mapped["ASTMetric | None"] = relationship(  # noqa: F821
        "ASTMetric", back_populates="parser_run", cascade="all, delete-orphan", uselist=False
    )

    def __repr__(self) -> str:
        return (
            f"<ParserRun id={self.id} file={self.file_id} "
            f"lang={self.language} status={self.status}>"
        )
