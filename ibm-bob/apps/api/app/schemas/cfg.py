"""Pydantic schemas for Phase 5 Control Flow API endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CFGSummaryResponse(BaseModel):
    """Aggregate summary statistics for Phase 5 Control Flow Analysis."""

    model_config = ConfigDict(from_attributes=True)

    scan_id: str
    total_cfgs: int
    total_basic_blocks: int
    total_edges: int
    total_branches: int
    total_loops: int
    average_cyclomatic_complexity: float
    max_cyclomatic_complexity: int


class CFGBlockResponse(BaseModel):
    """Basic Block response model."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    cfg_id: str
    scan_id: str
    sequence_number: int
    node_ids: list[str]
    statement_count: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    block_type: str
    is_entry: bool
    is_exit: bool
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class CFGEdgeResponse(BaseModel):
    """Control Flow Edge response model."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    cfg_id: str
    scan_id: str
    source_block_id: str
    target_block_id: str
    edge_type: str
    condition: str | None = None
    condition_node_id: str | None = None
    label: str | None = None
    source_line: int
    target_line: int
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class CFGBranchResponse(BaseModel):
    """Branch response model."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    cfg_id: str
    scan_id: str
    condition_node_id: str | None = None
    branch_type: str
    true_target_block_id: str | None = None
    false_target_block_id: str | None = None
    source_line: int
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class CFGLoopResponse(BaseModel):
    """Loop response model."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    cfg_id: str
    scan_id: str
    header_block_id: str
    body_block_ids: list[str]
    exit_block_ids: list[str]
    back_edge_ids: list[str]
    nesting_level: int
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class CFGResponse(BaseModel):
    """Control Flow Graph detail response model."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    file_id: str
    symbol_id: str | None = None
    name: str
    entry_block_id: str | None = None
    exit_block_id: str | None = None
    total_blocks: int
    total_edges: int
    total_branches: int
    total_loops: int
    cyclomatic_complexity: int
    has_unreachable_blocks: bool
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class CFGListResponse(BaseModel):
    """Paginated list response model for CFGs."""

    items: list[CFGResponse]
    total: int


class DominatorsResponse(BaseModel):
    """Dominators and Post-Dominators response model."""

    cfg_id: str
    dominators: dict[str, list[str]]
    immediate_dominators: dict[str, str | None]
    post_dominators: dict[str, list[str]]
    immediate_post_dominators: dict[str, str | None]


class PathAnalysisResponse(BaseModel):
    """Bounded execution path response model."""

    cfg_id: str
    start_block_id: str
    target_block_id: str
    total_paths_found: int
    paths: list[list[str]]
