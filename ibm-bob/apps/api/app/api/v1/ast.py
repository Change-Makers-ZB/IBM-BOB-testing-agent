"""
AST Code Intelligence API endpoints.

GET  /api/v1/scans/{scan_id}/ast/summary
GET  /api/v1/scans/{scan_id}/parser-status
GET  /api/v1/files/{file_id}/ast
GET  /api/v1/files/{file_id}/entities
GET  /api/v1/files/{file_id}/diagnostics
GET  /api/v1/entities/{entity_id}
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import ScanNotFoundError
from app.config.database import get_db
from app.repositories.ast_repository import ASTRepository
from app.schemas.ast import (
    ASTDiagnosticResponse,
    ASTNodeResponse,
    ASTSummaryResponse,
    DiagnosticListResponse,
    EntityListResponse,
    FileASTResponse,
    ParserStatusEntry,
    ParserStatusListResponse,
    ProgramEntityResponse,
)

router = APIRouter()


@router.get(
    "/scans/{scan_id}/ast/summary",
    response_model=ASTSummaryResponse,
    summary="Get scan AST summary metrics",
)
async def get_ast_summary(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ASTSummaryResponse:
    repo = ASTRepository(db)
    res = await repo.get_summary_for_scan(scan_id)
    return ASTSummaryResponse(**res)


@router.get(
    "/scans/{scan_id}/parser-status",
    response_model=ParserStatusListResponse,
    summary="Get parser breakdown for scan",
)
async def get_parser_status(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ParserStatusListResponse:
    repo = ASTRepository(db)
    items = await repo.get_parser_status_for_scan(scan_id)
    return ParserStatusListResponse(
        items=[ParserStatusEntry(**item) for item in items]
    )


@router.get(
    "/files/{file_id}/ast",
    response_model=FileASTResponse,
    summary="Get AST nodes for a file",
)
async def get_file_ast(
    file_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> FileASTResponse:
    repo = ASTRepository(db)
    run = await repo.get_parser_run_by_file(file_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No AST parser run found for file {file_id}",
        )

    nodes = await repo.get_file_ast_nodes(file_id)
    return FileASTResponse(
        file_id=file_id,
        parser_run_id=run.id,
        language=run.language,
        parser_name=run.parser_name,
        parser_version=run.parser_version,
        grammar_version=run.grammar_version,
        status=run.status,
        ast_node_count=run.ast_node_count,
        error_node_count=run.error_node_count,
        parse_duration_ms=run.parse_duration_ms,
        nodes=[ASTNodeResponse.model_validate(n) for n in nodes],
    )


@router.get(
    "/files/{file_id}/entities",
    response_model=EntityListResponse,
    summary="Get program entities for a file",
)
async def get_file_entities(
    file_id: uuid.UUID,
    entity_type: str | None = Query(None, description="Filter by entity type (function, class, import, etc.)"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> EntityListResponse:
    repo = ASTRepository(db)
    entities, total = await repo.get_file_entities(
        file_id, entity_type=entity_type, limit=limit, offset=offset
    )
    return EntityListResponse(
        items=[ProgramEntityResponse.model_validate(e) for e in entities],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/files/{file_id}/diagnostics",
    response_model=DiagnosticListResponse,
    summary="Get parser diagnostics for a file",
)
async def get_file_diagnostics(
    file_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> DiagnosticListResponse:
    repo = ASTRepository(db)
    diagnostics = await repo.get_file_diagnostics(file_id)
    return DiagnosticListResponse(
        items=[ASTDiagnosticResponse.model_validate(d) for d in diagnostics]
    )


@router.get(
    "/entities/{entity_id}",
    response_model=ProgramEntityResponse,
    summary="Get a program entity by ID",
)
async def get_entity(
    entity_id: str,
    db: AsyncSession = Depends(get_db),
) -> ProgramEntityResponse:
    repo = ASTRepository(db)
    entity = await repo.get_entity_by_id(entity_id)
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ProgramEntity {entity_id} not found",
        )
    return ProgramEntityResponse.model_validate(entity)
