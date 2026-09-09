"""Dependency ORM model.

Records a module-level dependency (import, include, inheritance, implementation, etc.).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import JSON, DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class DependencyType(str, Enum):
    """Canonical dependency types between modules."""

    IMPORT = "import"
    INCLUDE = "include"
    INHERITANCE = "inheritance"
    IMPLEMENTATION = "implementation"
    TYPE_DEPENDENCY = "type_dependency"
    MEMBER_DEPENDENCY = "member_dependency"
    CALL_DEPENDENCY = "call_dependency"
    UNKNOWN = "unknown"


class Dependency(Base):
    """SQLAlchemy model for an inter-module dependency."""

    __tablename__ = "dependencies"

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
    source_module_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("modules.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_module_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("modules.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    dependency_type: Mapped[str] = mapped_column(String(50), nullable=False)
    source_reference_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True)
    imported_symbol: Mapped[str | None] = mapped_column(String(512), nullable=True)
    alias: Mapped[str | None] = mapped_column(String(256), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    resolution_status: Mapped[str] = mapped_column(String(50), nullable=False, default="resolved")

    dependency_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<Dependency id={self.id} src={self.source_module_id} "
            f"tgt={self.target_module_id} type={self.dependency_type}>"
        )
