"""SQLAlchemy ORM models for Phase 6 Data Flow Intelligence Engine."""

from __future__ import annotations

import uuid
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class DataDefinitionModel(Base):
    """ORM model for symbol definitions."""

    __tablename__ = "data_definitions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cfg_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    block_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    symbol_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    definition_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    expression_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DataUseModel(Base):
    """ORM model for symbol uses."""

    __tablename__ = "data_uses"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cfg_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    block_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    symbol_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    use_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_column: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    expression_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DefUseEdgeModel(Base):
    """ORM model for Def-Use reaching edges."""

    __tablename__ = "def_use_edges"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    definition_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    use_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    cfg_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    block_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DataFlowEdgeModel(Base):
    """ORM model for value-transfer dependencies (parameter flow, return flow, assignment flow, etc.)."""

    __tablename__ = "data_flow_edges"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_entity_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    target_entity_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    edge_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    source_symbol_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    target_symbol_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    source_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    target_node_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    source_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    target_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    confidence: Mapped[str] = mapped_column(String(20), nullable=False, default="EXACT")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="RESOLVED")
    condition: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DataFlowFactModel(Base):
    """ORM model for reaching definition and live variable facts."""

    __tablename__ = "data_flow_facts"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cfg_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    analysis_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    block_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    definition_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    use_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    state: Mapped[str] = mapped_column(String(20), nullable=False)
    source_location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class DataFlowSummaryModel(Base):
    """ORM model for interprocedural function summaries."""

    __tablename__ = "data_flow_summaries"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    function_name: Mapped[str] = mapped_column(String(255), nullable=False)
    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    return_dependencies: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    global_reads: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    global_writes: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    field_reads: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    field_writes: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    may_throw: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    data_flow_edges_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class VariableLifetimeModel(Base):
    """ORM model for variable live ranges and lifetimes."""

    __tablename__ = "variable_lifetimes"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cfg_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    symbol_name: Mapped[str] = mapped_column(String(255), nullable=False)
    start_block_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    end_block_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    first_definition_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_use_line: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    live_blocks: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_live_at_exit: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class ClosureCaptureModel(Base):
    """ORM model for closure capture records."""

    __tablename__ = "closure_captures"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    outer_symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    inner_symbol_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    captured_symbol_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_location: Mapped[str] = mapped_column(String(255), nullable=False)
    capture_type: Mapped[str] = mapped_column(String(20), nullable=False, default="READ")


class DataFlowMetricModel(Base):
    """ORM model for aggregate scan data-flow metrics."""

    __tablename__ = "data_flow_metrics"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    total_definitions: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_uses: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_def_use_edges: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_use_def_edges: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reaching_definition_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    live_variable_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    dead_definition_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    dead_store_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    uninitialized_use_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    parameter_flow_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    return_flow_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    field_flow_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    closure_flow_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    data_flow_complexity_index: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
