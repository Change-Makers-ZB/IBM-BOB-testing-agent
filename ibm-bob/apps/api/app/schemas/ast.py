"""
AST Pydantic schemas for API requests and responses.
"""

from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict


class ASTSummaryResponse(BaseModel):
    """Aggregate summary of AST analysis for a scan."""

    model_config = ConfigDict(from_attributes=True)

    scan_id: uuid.UUID
    parsed_files: int
    failed_files: int
    unsupported_files: int
    total_ast_nodes: int
    total_functions: int
    total_classes: int
    total_imports: int
    total_exports: int
    total_syntax_errors: int
    parse_duration_seconds: float | None = None


class ParserStatusEntry(BaseModel):
    """Parser status entry per language."""

    model_config = ConfigDict(from_attributes=True)

    language: str
    parser_level: int
    parser_name: str
    parser_version: str
    status: str
    file_count: int
    parsed_count: int
    failed_count: int
    error_count: int


class ParserStatusListResponse(BaseModel):
    """List of parser status entries."""

    items: list[ParserStatusEntry]


class ASTNodeResponse(BaseModel):
    """AST / CST node response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    parser_run_id: str
    file_id: str
    language: str
    node_type: str
    named: bool
    field_name: str | None = None
    parent_id: str | None = None
    sibling_index: int
    depth: int
    start_byte: int
    end_byte: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    text_hash: str | None = None
    is_error: bool
    is_missing: bool


class FileASTResponse(BaseModel):
    """File AST tree and metadata response."""

    model_config = ConfigDict(from_attributes=True)

    file_id: uuid.UUID
    parser_run_id: str
    language: str
    parser_name: str
    parser_version: str
    grammar_version: str
    status: str
    ast_node_count: int
    error_node_count: int
    parse_duration_ms: float
    nodes: list[ASTNodeResponse]


class ProgramEntityResponse(BaseModel):
    """Semantic program entity response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    file_id: str
    parser_run_id: str
    language: str
    entity_type: str
    name: str
    qualified_name: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    parent_id: str | None = None
    entity_metadata: dict[str, Any] | None = None


class EntityListResponse(BaseModel):
    """Paginated list of program entities."""

    items: list[ProgramEntityResponse]
    total: int
    limit: int
    offset: int


class ASTDiagnosticResponse(BaseModel):
    """Parser diagnostic response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    file_id: str
    parser_run_id: str
    severity: str
    message: str
    node_type: str | None = None
    error_code: str | None = None
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    parser: str
    parser_version: str


class DiagnosticListResponse(BaseModel):
    """List of diagnostics for a file."""

    items: list[ASTDiagnosticResponse]
