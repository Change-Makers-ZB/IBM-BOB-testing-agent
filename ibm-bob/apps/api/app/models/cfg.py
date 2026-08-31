"""ORM models for Phase 5 Control Flow Intelligence Engine."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Boolean, Float, Integer, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class BlockType(str, enum.Enum):
    ENTRY = "ENTRY"
    NORMAL = "NORMAL"
    CONDITION = "CONDITION"
    LOOP_HEADER = "LOOP_HEADER"
    LOOP_BODY = "LOOP_BODY"
    LOOP_EXIT = "LOOP_EXIT"
    SWITCH = "SWITCH"
    CASE = "CASE"
    EXCEPTION = "EXCEPTION"
    FINALLY = "FINALLY"
    RETURN = "RETURN"
    THROW = "THROW"
    BREAK = "BREAK"
    CONTINUE = "CONTINUE"
    EXIT = "EXIT"
    UNREACHABLE = "UNREACHABLE"
    ASYNC = "ASYNC"
    GENERATOR = "GENERATOR"
    OTHER = "OTHER"


class EdgeType(str, enum.Enum):
    SEQUENTIAL = "SEQUENTIAL"
    TRUE_BRANCH = "TRUE_BRANCH"
    FALSE_BRANCH = "FALSE_BRANCH"
    LOOP_BACK = "LOOP_BACK"
    LOOP_EXIT = "LOOP_EXIT"
    BREAK = "BREAK"
    CONTINUE = "CONTINUE"
    RETURN = "RETURN"
    THROW = "THROW"
    EXCEPTION = "EXCEPTION"
    CATCH = "CATCH"
    FINALLY = "FINALLY"
    CASE = "CASE"
    DEFAULT = "DEFAULT"
    MATCH = "MATCH"
    SHORT_CIRCUIT_TRUE = "SHORT_CIRCUIT_TRUE"
    SHORT_CIRCUIT_FALSE = "SHORT_CIRCUIT_FALSE"
    CONDITIONAL = "CONDITIONAL"
    ASYNC = "ASYNC"
    GENERATOR = "GENERATOR"
    UNKNOWN = "UNKNOWN"


class BranchType(str, enum.Enum):
    IF = "IF"
    ELIF = "ELIF"
    WHILE = "WHILE"
    FOR = "FOR"
    SWITCH = "SWITCH"
    MATCH = "MATCH"
    TERNARY = "TERNARY"
    SHORT_CIRCUIT_AND = "SHORT_CIRCUIT_AND"
    SHORT_CIRCUIT_OR = "SHORT_CIRCUIT_OR"
    PATTERN = "PATTERN"
    EXCEPTION = "EXCEPTION"
    OTHER = "OTHER"


class ControlFlowGraph(Base):
    """Represents a Control Flow Graph for a single executable unit (function/method/constructor/lambda)."""

    __tablename__ = "control_flow_graphs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    file_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    symbol_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)

    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    entry_block_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    exit_block_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    total_blocks: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_edges: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_branches: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_loops: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    cyclomatic_complexity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    has_unreachable_blocks: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class CFGBlock(Base):
    """Represents a Basic Block within a Control Flow Graph."""

    __tablename__ = "cfg_blocks"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    cfg_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    node_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    statement_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    start_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    end_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    block_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default=BlockType.NORMAL.value
    )
    is_entry: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_exit: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class CFGEdge(Base):
    """Represents a directed Control Flow Edge between two Basic Blocks."""

    __tablename__ = "cfg_edges"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    cfg_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)

    source_block_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    target_block_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)

    edge_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default=EdgeType.SEQUENTIAL.value
    )
    condition: Mapped[str | None] = mapped_column(Text, nullable=True)
    condition_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    label: Mapped[str | None] = mapped_column(String(100), nullable=True)

    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    target_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class CFGBranch(Base):
    """Represents a conditional decision point within a Control Flow Graph."""

    __tablename__ = "cfg_branches"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    cfg_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)

    condition_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    branch_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default=BranchType.IF.value
    )

    true_target_block_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    false_target_block_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class CFGLoop(Base):
    """Represents a natural loop within a Control Flow Graph."""

    __tablename__ = "cfg_loops"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    cfg_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)

    header_block_id: Mapped[str] = mapped_column(String(36), nullable=False)
    body_block_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    exit_block_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    back_edge_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    nesting_level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class CFGPathCondition(Base):
    """Represents a branch predicate along a execution path."""

    __tablename__ = "cfg_path_conditions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    cfg_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    scan_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)

    expression_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    expression_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    branch_type: Mapped[str] = mapped_column(String(50), nullable=False, default="IF")
    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    polarity: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False, default=lambda: datetime.now(timezone.utc)
    )
