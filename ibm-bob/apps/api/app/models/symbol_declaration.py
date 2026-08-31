"""SymbolDeclaration ORM model.

Links a Symbol to the source node location where it is introduced.
"""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class SymbolDeclaration(Base):
    """SQLAlchemy model for a symbol declaration."""

    __tablename__ = "symbol_declarations"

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
    symbol_id: Mapped[str] = mapped_column(
        sa.String(36),
        ForeignKey("symbols.id", ondelete="CASCADE"),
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
    )

    name: Mapped[str] = mapped_column(String(512), nullable=False)
    declaration_kind: Mapped[str] = mapped_column(String(50), nullable=False)

    start_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_byte: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    modifiers: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    declaration_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<SymbolDeclaration id={self.id} symbol_id={self.symbol_id} name={self.name!r}>"
