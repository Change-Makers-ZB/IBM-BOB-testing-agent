"""Pydantic V2 response schemas for Phase 6 Data Flow API endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class DataDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    cfg_id: str
    block_id: str
    symbol_id: str
    symbol_name: str
    source_node_id: str | None = None
    definition_type: str
    source_line: int
    source_column: int
    expression_node_id: str | None = None
    metadata_json: dict[str, Any] | None = None


class DataUseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    cfg_id: str
    block_id: str
    symbol_id: str
    symbol_name: str
    source_node_id: str | None = None
    use_type: str
    source_line: int
    source_column: int
    expression_node_id: str | None = None
    metadata_json: dict[str, Any] | None = None


class DefUseEdgeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    definition_id: str
    use_id: str
    symbol_id: str
    cfg_id: str
    block_id: str
    metadata_json: dict[str, Any] | None = None


class DataFlowEdgeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    source_entity_id: str
    target_entity_id: str
    edge_type: str
    source_symbol_id: str | None = None
    target_symbol_id: str | None = None
    source_node_id: str | None = None
    target_node_id: str | None = None
    source_line: int
    target_line: int
    confidence: str
    status: str
    condition: str | None = None
    metadata_json: dict[str, Any] | None = None


class DataFlowSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    symbol_id: str
    function_name: str
    parameters: dict[str, Any] | None = None
    return_dependencies: dict[str, Any] | None = None
    global_reads: dict[str, Any] | None = None
    global_writes: dict[str, Any] | None = None
    field_reads: dict[str, Any] | None = None
    field_writes: dict[str, Any] | None = None
    may_throw: bool
    data_flow_edges_count: int
    metadata_json: dict[str, Any] | None = None


class VariableLifetimeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    cfg_id: str
    symbol_id: str
    symbol_name: str
    start_block_id: str | None = None
    end_block_id: str | None = None
    first_definition_line: int
    last_use_line: int
    live_blocks: dict[str, Any] | None = None
    is_live_at_exit: bool


class DataFlowMetricResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    scan_id: str
    total_definitions: int
    total_uses: int
    total_def_use_edges: int
    total_use_def_edges: int
    reaching_definition_count: int
    live_variable_count: int
    dead_definition_count: int
    dead_store_count: int
    uninitialized_use_count: int
    parameter_flow_count: int
    return_flow_count: int
    field_flow_count: int
    closure_flow_count: int
    data_flow_complexity_index: float


class DataDefinitionListResponse(BaseModel):
    items: list[DataDefinitionResponse]
    total: int


class DataUseListResponse(BaseModel):
    items: list[DataUseResponse]
    total: int


class DataFlowEdgeListResponse(BaseModel):
    items: list[DataFlowEdgeResponse]
    total: int


class SymbolDataFlowResponse(BaseModel):
    definitions: list[DataDefinitionResponse]
    uses: list[DataUseResponse]
    edges: list[DataFlowEdgeResponse]


class CFGDataFlowResponse(BaseModel):
    definitions: list[DataDefinitionResponse]
    uses: list[DataUseResponse]
    edges: list[DataFlowEdgeResponse]
