"""
ASTMetric ORM model.

One row per ParserRun (one per file per scan). Stores aggregate counts
for quick queries without scanning all ast_nodes or program_entities.
"""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ASTMetric(Base):
    """SQLAlchemy model for per-file AST aggregate metrics."""

    __tablename__ = "ast_metrics"

    id: Mapped[str] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    parser_run_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("parser_runs.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    file_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("file_records.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    scan_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Node counts
    ast_node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    named_node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Tree metrics
    max_depth: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Entity counts
    function_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    class_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    import_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    export_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    variable_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    docstring_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    parser_run: Mapped["ParserRun"] = relationship(  # noqa: F821
        "ParserRun", back_populates="metric"
    )

    def __repr__(self) -> str:
        return (
            f"<ASTMetric file={self.file_id} "
            f"nodes={self.ast_node_count} fns={self.function_count} "
            f"cls={self.class_count}>"
        )
