"""Module ORM model.

Represents a semantic module boundary within a repository (a file, package, or namespace).
"""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class Module(Base):
    """SQLAlchemy model for a semantic code module."""

    __tablename__ = "modules"

    id: Mapped[str] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    file_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("file_records.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    module_name: Mapped[str] = mapped_column(String(256), nullable=False)
    qualified_name: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    package: Mapped[str | None] = mapped_column(String(256), nullable=True)
    namespace: Mapped[str | None] = mapped_column(String(256), nullable=True)
    path: Mapped[str] = mapped_column(Text, nullable=False)
    parent_module_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("modules.id", ondelete="SET NULL"),
        nullable=True,
    )
    module_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Module id={self.id} name={self.module_name!r} qname={self.qualified_name!r}>"
