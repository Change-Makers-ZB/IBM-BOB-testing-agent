"""
Phase 7: Unified Code Knowledge Graph (UCKG) ORM Models.

Defines KnowledgeGraphNode, KnowledgeGraphEdge, KnowledgeGraphSnapshot,
KnowledgeGraphDiagnostic, and KnowledgeGraphMetric models.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class KnowledgeGraphNode(Base):
    """SQLAlchemy model for a canonical node in the Knowledge Graph."""

    __tablename__ = "knowledge_graph_nodes"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    repository_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    node_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    canonical_key: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    qualified_name: Mapped[str] = mapped_column(String(500), nullable=False, index=True)

    language: Mapped[str | None] = mapped_column(String(50), nullable=True)
    file_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    source_node_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    symbol_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)

    start_line: Mapped[int | None] = mapped_column(Integer, nullable=True)
    start_column: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_line: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_column: Mapped[int | None] = mapped_column(Integer, nullable=True)

    phase_origin: Mapped[str] = mapped_column(String(50), nullable=False, default="PHASE_1")
    semantic_status: Mapped[str] = mapped_column(String(50), nullable=False, default="RESOLVED")
    node_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<KnowledgeGraphNode id={self.id} type={self.node_type} key={self.canonical_key}>"


class KnowledgeGraphEdge(Base):
    """SQLAlchemy model for a typed directed edge in the Knowledge Graph."""

    __tablename__ = "knowledge_graph_edges"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_node_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("knowledge_graph_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_node_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("knowledge_graph_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    edge_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    phase_origin: Mapped[str] = mapped_column(String(50), nullable=False, default="PHASE_1", index=True)
    resolution_status: Mapped[str] = mapped_column(String(50), nullable=False, default="EXACT")
    confidence: Mapped[str] = mapped_column(String(20), nullable=False, default="HIGH")

    source_file_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    source_line: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_column: Mapped[int | None] = mapped_column(Integer, nullable=True)
    target_file_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    target_line: Mapped[int | None] = mapped_column(Integer, nullable=True)
    target_column: Mapped[int | None] = mapped_column(Integer, nullable=True)

    condition: Mapped[str | None] = mapped_column(Text, nullable=True)
    edge_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<KnowledgeGraphEdge id={self.id} type={self.edge_type} source={self.source_node_id} target={self.target_node_id}>"


class KnowledgeGraphSnapshot(Base):
    """SQLAlchemy model for Knowledge Graph snapshots per scan."""

    __tablename__ = "knowledge_graph_snapshots"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    repository_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    schema_version: Mapped[str] = mapped_column(String(20), nullable=False, default="1.0")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="COMPLETED")

    node_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    edge_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    provenance_completeness: Mapped[float] = mapped_column(Float, nullable=False, default=100.0)
    resolution_rate: Mapped[float] = mapped_column(Float, nullable=False, default=100.0)
    orphan_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duplicate_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    analysis_versions: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class KnowledgeGraphDiagnostic(Base):
    """SQLAlchemy model for graph validation diagnostics."""

    __tablename__ = "knowledge_graph_diagnostics"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="WARNING")
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    entity_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class KnowledgeGraphMetric(Base):
    """SQLAlchemy model for graph summary metrics per scan."""

    __tablename__ = "knowledge_graph_metrics"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    scan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("scans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    metrics_data: Mapped[dict] = mapped_column(JSON, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
