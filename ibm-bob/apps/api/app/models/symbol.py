"""Symbol ORM model.

Represents a resolved programming symbol (class, function, variable, import, etc.).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class SymbolKind(str, Enum):
    """Canonical symbol kinds."""

    MODULE = "module"
    PACKAGE = "package"
    NAMESPACE = "namespace"
    CLASS = "class"
    INTERFACE = "interface"
    ENUM = "enum"
    FUNCTION = "function"
    METHOD = "method"
    CONSTRUCTOR = "constructor"
    VARIABLE = "variable"
    CONSTANT = "constant"
    PARAMETER = "parameter"
    FIELD = "field"
    PROPERTY = "property"
    TYPE = "type"
    TYPE_PARAMETER = "type_parameter"
    IMPORT_ALIAS = "import_alias"
    UNKNOWN = "unknown"


class Symbol(Base):
    """SQLAlchemy model for a program symbol."""

    __tablename__ = "symbols"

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
    scope_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("scopes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    qualified_name: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    symbol_kind: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    declaration_node_id: Mapped[str | None] = mapped_column(sa.String(36), nullable=True)
    parent_symbol_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("symbols.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    visibility: Mapped[str] = mapped_column(String(50), nullable=False, default="public")
    is_exported: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_imported: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_external: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    start_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    symbol_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Symbol id={self.id} kind={self.symbol_kind} qname={self.qualified_name!r}>"
