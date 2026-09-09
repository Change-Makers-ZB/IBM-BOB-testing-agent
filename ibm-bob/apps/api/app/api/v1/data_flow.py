"""REST API endpoints for Phase 6 Data Flow Intelligence Engine."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.repositories.data_flow_repository import DataFlowRepository
from app.schemas.data_flow import (
    DataDefinitionListResponse,
    DataDefinitionResponse,
    DataFlowEdgeListResponse,
    DataFlowEdgeResponse,
    DataFlowMetricResponse,
    DataFlowSummaryResponse,
    DataUseListResponse,
    DataUseResponse,
    VariableLifetimeResponse,
)

router = APIRouter()
scans_router = APIRouter()
symbols_router = APIRouter()
functions_router = APIRouter()
cfgs_router = APIRouter()


@scans_router.get(
    "/scans/{scan_id}/data-flow/summary",
    response_model=DataFlowMetricResponse,
    summary="Get Data Flow metrics summary for a scan",
)
async def get_data_flow_summary(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> DataFlowMetricResponse:
    repo = DataFlowRepository(db)
    metrics = await repo.get_data_flow_metrics(scan_id)
    if not metrics:
        return DataFlowMetricResponse(
            scan_id=str(scan_id),
            total_definitions=0,
            total_uses=0,
            total_def_use_edges=0,
            total_use_def_edges=0,
            reaching_definition_count=0,
            live_variable_count=0,
            dead_definition_count=0,
            dead_store_count=0,
            uninitialized_use_count=0,
            parameter_flow_count=0,
            return_flow_count=0,
            field_flow_count=0,
            closure_flow_count=0,
            data_flow_complexity_index=0.0,
        )
    return DataFlowMetricResponse.model_validate(metrics)


@scans_router.get(
    "/scans/{scan_id}/data-flow/definitions",
    response_model=DataDefinitionListResponse,
    summary="List symbol definitions for a scan",
)
async def list_definitions_by_scan(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataDefinitionListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_definitions(scan_id, limit=limit, offset=offset)
    return DataDefinitionListResponse(
        items=[DataDefinitionResponse.model_validate(d) for d in items],
        total=total,
    )


@scans_router.get(
    "/scans/{scan_id}/data-flow/uses",
    response_model=DataUseListResponse,
    summary="List symbol uses for a scan",
)
async def list_uses_by_scan(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataUseListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_uses(scan_id, limit=limit, offset=offset)
    return DataUseListResponse(
        items=[DataUseResponse.model_validate(u) for u in items],
        total=total,
    )


@scans_router.get(
    "/scans/{scan_id}/data-flow/edges",
    response_model=DataFlowEdgeListResponse,
    summary="List value flow edges for a scan",
)
async def list_data_flow_edges_by_scan(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataFlowEdgeListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_edges(scan_id, limit=limit, offset=offset)
    return DataFlowEdgeListResponse(
        items=[e for e in items],
        total=total,
    )


@scans_router.get(
    "/scans/{scan_id}/data-flow/uninitialized",
    response_model=DataUseListResponse,
    summary="Get uninitialized variable uses for a scan",
)
async def get_uninitialized_uses(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataUseListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_uninitialized_uses(scan_id, limit=limit, offset=offset)
    return DataUseListResponse(
        items=[DataUseResponse.model_validate(u) for u in items],
        total=total,
    )


@scans_router.get(
    "/scans/{scan_id}/data-flow/dead-definitions",
    response_model=DataDefinitionListResponse,
    summary="Get dead definitions for a scan",
)
async def get_dead_definitions(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataDefinitionListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_dead_definitions(scan_id, limit=limit, offset=offset)
    return DataDefinitionListResponse(
        items=[DataDefinitionResponse.model_validate(d) for d in items],
        total=total,
    )


@scans_router.get(
    "/scans/{scan_id}/data-flow/dead-stores",
    response_model=DataDefinitionListResponse,
    summary="Get dead stores for a scan",
)
async def get_dead_stores(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataDefinitionListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_dead_stores(scan_id, limit=limit, offset=offset)
    return DataDefinitionListResponse(
        items=[DataDefinitionResponse.model_validate(d) for d in items],
        total=total,
    )


@symbols_router.get(
    "/symbols/{symbol_id}/data-flow",
    summary="Get complete data flow for a specific symbol",
)
async def get_symbol_data_flow(
    symbol_id: str,
    scan_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    repo = DataFlowRepository(db)
    data = await repo.get_symbol_data_flow(scan_id, symbol_id=symbol_id)
    return {
        "definitions": [DataDefinitionResponse.model_validate(d) for d in data["definitions"]],
        "uses": [DataUseResponse.model_validate(u) for u in data["uses"]],
        "edges": [DataFlowEdgeResponse.model_validate(e) for e in data["edges"]],
    }


@symbols_router.get(
    "/symbols/{symbol_id}/definitions",
    response_model=DataDefinitionListResponse,
    summary="Get definitions for a specific symbol",
)
async def get_symbol_definitions(
    symbol_id: str,
    scan_id: str = Query(...),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataDefinitionListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_definitions(scan_id, symbol_id=symbol_id, limit=limit, offset=offset)
    return DataDefinitionListResponse(
        items=[DataDefinitionResponse.model_validate(d) for d in items],
        total=total,
    )


@symbols_router.get(
    "/symbols/{symbol_id}/uses",
    response_model=DataUseListResponse,
    summary="Get uses for a specific symbol",
)
async def get_symbol_uses(
    symbol_id: str,
    scan_id: str = Query(...),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> DataUseListResponse:
    repo = DataFlowRepository(db)
    items, total = await repo.list_uses(scan_id, symbol_id=symbol_id, limit=limit, offset=offset)
    return DataUseListResponse(
        items=[DataUseResponse.model_validate(u) for u in items],
        total=total,
    )


@symbols_router.get(
    "/symbols/{symbol_id}/lifetime",
    response_model=VariableLifetimeResponse,
    summary="Get variable lifetime metrics for a symbol",
)
async def get_symbol_lifetime(
    symbol_id: str,
    scan_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> VariableLifetimeResponse:
    repo = DataFlowRepository(db)
    lt = await repo.get_variable_lifetime(scan_id, symbol_id=symbol_id)
    if not lt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lifetime info for symbol '{symbol_id}' not found",
        )
    return VariableLifetimeResponse.model_validate(lt)


@cfgs_router.get(
    "/cfgs/{cfg_id}/data-flow",
    summary="Get complete data flow for a specific CFG",
)
async def get_cfg_data_flow(
    cfg_id: str,
    scan_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    repo = DataFlowRepository(db)
    data = await repo.get_cfg_data_flow(scan_id, cfg_id=cfg_id)
    return {
        "definitions": [DataDefinitionResponse.model_validate(d) for d in data["definitions"]],
        "uses": [DataUseResponse.model_validate(u) for u in data["uses"]],
        "edges": [DataFlowEdgeResponse.model_validate(e) for e in data["edges"]],
    }


@functions_router.get(
    "/functions/{symbol_id}/data-flow-summary",
    response_model=DataFlowSummaryResponse,
    summary="Get function data-flow summary for a symbol",
)
async def get_function_data_flow_summary(
    symbol_id: str,
    scan_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> DataFlowSummaryResponse:
    repo = DataFlowRepository(db)
    summary = await repo.get_function_summary(scan_id, symbol_id=symbol_id)
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Data flow summary for function '{symbol_id}' not found",
        )
    return DataFlowSummaryResponse.model_validate(summary)
