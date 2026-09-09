"""SymbolReference ORM model.

Records a reference/usage of a symbol with resolution status.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class ResolutionStatus(str, Enum):
    """Canonical resolution status values."""

    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"
    AMBIGUOUS = "ambiguous"
    EXTERNAL = "external"
    DYNAMIC = "dynamic"
    UNSUPPORTED = "unsupported"


class ReferenceKind(str, Enum):
    """Canonical reference kinds."""

    READ = "read"
    WRITE = "write"
    CALL = "call"
    TYPE_REFERENCE = "type_reference"
    INHERITANCE = "inheritance"
    IMPLEMENTATION = "implementation"
    IMPORT = "import"
    EXPORT = "export"
    ATTRIBUTE_ACCESS = "attribute_access"
    METHOD_ACCESS = "method_access"
    CONSTRUCTOR_CALL = "constructor_call"
    DECORATOR_REFERENCE = "decorator_reference"
    ANNOTATION_REFERENCE = "annotation_reference"
    GENERIC_REFERENCE = "generic_reference"
    UNKNOWN = "unknown"


class SymbolReference(Base):
    """SQLAlchemy model for a symbol reference."""

    __tablename__ = "symbol_references"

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
    file_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("file_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    node_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True)
    scope_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("scopes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    source_text: Mapped[str] = mapped_column(Text, nullable=False)
    referenced_name: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    reference_kind: Mapped[str] = mapped_column(String(50), nullable=False)

    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    resolution_status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    resolved_symbol_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("symbols.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    resolution_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    candidate_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    candidates_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    reference_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<SymbolReference id={self.id} ref_name={self.referenced_name!r} "
            f"status={self.resolution_status}>"
        )
