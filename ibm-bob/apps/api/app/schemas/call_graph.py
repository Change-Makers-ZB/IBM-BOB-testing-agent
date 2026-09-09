"""Pydantic schemas for Phase 4 Call Graph API endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class CallSiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    file_id: str
    caller_symbol_id: str | None = None
    callee_symbol_id: str | None = None
    source_node_id: str | None = None
    source_text: str
    callee_name: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    call_kind: str
    resolution_status: str
    resolution_reason: str | None = None
    dispatch_kind: str
    confidence: float
    call_metadata: dict[str, Any] = {}


class CallSiteListResponse(BaseModel):
    call_sites: list[CallSiteResponse]
    total: int
    limit: int
    offset: int


class CallEdgeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    caller_symbol_id: str
    callee_symbol_id: str
    call_site_id: str | None = None
    edge_type: str
    resolution_status: str
    dispatch_kind: str
    source_file_id: str
    source_line: int
    edge_metadata: dict[str, Any] = {}


class CallEdgeListResponse(BaseModel):
    edges: list[CallEdgeResponse]
    total: int
    limit: int
    offset: int


class CallGraphSummaryResponse(BaseModel):
    scan_id: str
    total_call_sites: int
    total_call_edges: int
    resolved_calls: int
    unresolved_calls: int
    ambiguous_calls: int
    dynamic_calls: int
    external_calls: int
    resolution_rate_percentage: float
    max_fan_in: int
    max_fan_out: int


class CallPathResponse(BaseModel):
    source_symbol_id: str
    target_symbol_id: str
    path: list[str]
    length: int
    edges: list[dict[str, Any]]
