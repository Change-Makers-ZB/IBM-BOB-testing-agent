"""
ProgramEntity ORM model.

A ProgramEntity is a semantic unit extracted from source code:
function, class, method, import, variable, interface, enum, etc.
Each entity has a deterministic qualified name and source location.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class EntityType(str, Enum):
    """Canonical entity types across all languages."""

    MODULE = "module"
    CLASS = "class"
    INTERFACE = "interface"
    FUNCTION = "function"
    METHOD = "method"
    CONSTRUCTOR = "constructor"
    PARAMETER = "parameter"
    VARIABLE = "variable"
    CONSTANT = "constant"
    FIELD = "field"
    PROPERTY = "property"
    IMPORT = "import"
    EXPORT = "export"
    TYPE_ALIAS = "type_alias"
    ENUM = "enum"
    ENUM_MEMBER = "enum_member"
    DECORATOR = "decorator"
    ANNOTATION = "annotation"
    COMMENT = "comment"
    DOCSTRING = "docstring"
    NAMESPACE = "namespace"
    PACKAGE = "package"
    STRUCT = "struct"
    TEMPLATE = "template"
    GENERIC = "generic"
    EXCEPTION = "exception"


class ProgramEntity(Base):
    """SQLAlchemy model for a single semantic code entity."""

    __tablename__ = "program_entities"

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
    ast_node_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("ast_nodes.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Identity
    language: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(512), nullable=False)
    qualified_name: Mapped[str] = mapped_column(Text, nullable=False, index=True)

    # Source location (0-indexed)
    start_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Hierarchy
    parent_id: Mapped[str | None] = mapped_column(
        sa.String(36),
        ForeignKey("program_entities.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Language-specific extras (is_async, visibility, return_type, decorators, etc.)
    entity_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    parser_run: Mapped["ParserRun"] = relationship(  # noqa: F821
        "ParserRun", back_populates="entities"
    )

    def __repr__(self) -> str:
        return (
            f"<ProgramEntity id={self.id} type={self.entity_type} "
            f"name={self.name!r} lang={self.language}>"
        )
