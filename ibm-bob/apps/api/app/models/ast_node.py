"""
ASTNode ORM model.

Stores a single CST node produced by Tree-sitter. One row per node per file
per scan. Source locations (start/end line/col/byte) are preserved exactly.

IDs are deterministic (sha256-derived) to allow idempotent re-parsing.
"""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class ASTNode(Base):
    """SQLAlchemy model for a single CST node."""

    __tablename__ = "ast_nodes"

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

    # Node identity
    language: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    node_type: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    named: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    field_name: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Tree structure
    parent_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("ast_nodes.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    sibling_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    depth: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Source location (0-indexed lines/columns, byte offsets)
    start_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0, index=True)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Content fingerprint — hash of node text, NOT the text itself
    text_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Flags
    is_error: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    is_missing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    parser_run: Mapped["ParserRun"] = relationship("ParserRun", back_populates="ast_nodes")  # noqa: F821

    def __repr__(self) -> str:
        return (
            f"<ASTNode id={self.id} type={self.node_type} "
            f"line={self.start_line} depth={self.depth}>"
        )
