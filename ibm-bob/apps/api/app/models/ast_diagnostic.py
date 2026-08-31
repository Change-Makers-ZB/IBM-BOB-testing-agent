"""
ASTDiagnostic ORM model.

Stores a single parser diagnostic (ERROR or WARNING) produced during
syntax analysis of a file. Used by the frontend diagnostics panel.
"""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ASTDiagnostic(Base):
    """SQLAlchemy model for a single parser diagnostic."""

    __tablename__ = "ast_diagnostics"

    id: Mapped[str] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    parser_run_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("parser_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    file_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("file_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Severity
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)  # info|warning|error

    # Content
    message: Mapped[str] = mapped_column(Text, nullable=False)
    node_type: Mapped[str | None] = mapped_column(String(200), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Source location (0-indexed)
    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Parser identity
    parser: Mapped[str] = mapped_column(String(200), nullable=False)
    parser_version: Mapped[str] = mapped_column(String(50), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    parser_run: Mapped["ParserRun"] = relationship(  # noqa: F821
        "ParserRun", back_populates="diagnostics"
    )

    def __repr__(self) -> str:
        return (
            f"<ASTDiagnostic id={self.id} severity={self.severity} "
            f"line={self.start_line} code={self.error_code}>"
        )
