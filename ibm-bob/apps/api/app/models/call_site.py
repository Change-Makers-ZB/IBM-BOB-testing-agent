"""CallSite ORM model for Phase 4 Call Graph Intelligence."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class CallKind(str, enum.Enum):
    FUNCTION_CALL = "function_call"
    METHOD_CALL = "method_call"
    CONSTRUCTOR_CALL = "constructor_call"
    STATIC_METHOD_CALL = "static_method_call"
    SUPER_CALL = "super_call"
    CALLBACK = "callback"
    FUNCTION_REFERENCE = "function_reference"
    ASYNC_CALL = "async_call"
    GENERATOR_CALL = "generator_call"
    DECORATOR_CALL = "decorator_call"
    IMPORT_CALL = "import_call"
    EXTERNAL_CALL = "external_call"
    UNKNOWN_CALL = "unknown_call"


class CallResolutionStatus(str, enum.Enum):
    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"
    AMBIGUOUS = "ambiguous"
    EXTERNAL = "external"
    DYNAMIC = "dynamic"
    UNSUPPORTED = "unsupported"


class DispatchKind(str, enum.Enum):
    DIRECT = "direct"
    STATIC = "static"
    VIRTUAL = "virtual"
    INTERFACE = "interface"
    INHERITED = "inherited"
    OVERRIDDEN = "overridden"
    DYNAMIC = "dynamic"
    UNKNOWN = "unknown"


class CallSite(Base):
    """Represents a specific function or method invocation expression in source code."""

    __tablename__ = "call_sites"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    file_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    caller_symbol_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    callee_symbol_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)

    source_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    source_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    callee_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)

    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    call_kind: Mapped[str] = mapped_column(
        String(50), nullable=False, default=CallKind.FUNCTION_CALL.value
    )
    resolution_status: Mapped[str] = mapped_column(
        String(50), nullable=False, default=CallResolutionStatus.UNRESOLVED.value
    )
    resolution_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    dispatch_kind: Mapped[str] = mapped_column(
        String(50), nullable=False, default=DispatchKind.UNKNOWN.value
    )
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    call_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self) -> str:
        return (
            f"<CallSite id={self.id} callee='{self.callee_name}' "
            f"kind={self.call_kind} status={self.resolution_status}>"
        )
