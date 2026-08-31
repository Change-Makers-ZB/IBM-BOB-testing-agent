"""CallEdge ORM model for Phase 4 Call Graph Intelligence."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Integer, String
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class EdgeType(str, enum.Enum):
    DIRECT = "direct"
    STATIC = "static"
    VIRTUAL = "virtual"
    DYNAMIC = "dynamic"
    CALLBACK = "callback"
    CONSTRUCTOR = "constructor"
    SUPER = "super"
    EXTERNAL = "external"
    UNKNOWN = "unknown"


class CallEdge(Base):
    """Represents a directed call graph edge between a caller symbol and a callee symbol."""

    __tablename__ = "call_edges"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    caller_symbol_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    callee_symbol_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    call_site_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)

    edge_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default=EdgeType.DIRECT.value
    )
    resolution_status: Mapped[str] = mapped_column(String(50), nullable=False, default="resolved")
    dispatch_kind: Mapped[str] = mapped_column(String(50), nullable=False, default="direct")

    source_file_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    edge_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self) -> str:
        return (
            f"<CallEdge id={self.id} caller={self.caller_symbol_id} -> callee={self.callee_symbol_id} "
            f"type={self.edge_type}>"
        )
