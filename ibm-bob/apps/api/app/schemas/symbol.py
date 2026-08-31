"""Symbol and Module API schemas for Phase 3."""

from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SymbolResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    file_id: str
    scope_id: str | None = None
    name: str
    qualified_name: str
    symbol_kind: str
    language: str
    declaration_node_id: str | None = None
    parent_symbol_id: str | None = None
    visibility: str = "public"
    is_exported: bool = False
    is_imported: bool = False
    is_external: bool = False
    start_line: int = 0
    start_column: int = 0
    end_line: int = 0
    end_column: int = 0


class SymbolListResponse(BaseModel):
    symbols: list[SymbolResponse]
    total: int
    limit: int
    offset: int


class SymbolReferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    file_id: str
    node_id: str | None = None
    scope_id: str | None = None
    source_text: str
    referenced_name: str
    reference_kind: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    resolution_status: str
    resolved_symbol_id: str | None = None
    resolution_reason: str | None = None


class ModuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    file_id: str | None = None
    module_name: str
    qualified_name: str
    language: str
    package: str | None = None
    namespace: str | None = None
    path: str


class DependencyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    source_module_id: str
    target_module_id: str | None = None
    dependency_type: str
    imported_symbol: str | None = None
    alias: str | None = None
    confidence: float = 1.0
    resolution_status: str = "resolved"


class ResolutionSummaryResponse(BaseModel):
    scan_id: str
    total_symbols: int
    total_references: int
    resolved_references: int
    unresolved_references: int
    external_references: int
    resolution_rate_percentage: float
