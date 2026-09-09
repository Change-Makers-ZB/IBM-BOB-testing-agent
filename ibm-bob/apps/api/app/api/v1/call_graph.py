"""FastAPI router for Phase 4 Call Graph Intelligence endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.repositories.call_graph_repository import CallGraphRepository
from app.schemas.call_graph import (
    CallEdgeListResponse,
    CallEdgeResponse,
    CallGraphSummaryResponse,
    CallSiteListResponse,
    CallSiteResponse,
)

router = APIRouter(prefix="/call-graph", tags=["Phase 4 — Call Graph Intelligence"])
scans_router = APIRouter(prefix="/scans", tags=["Phase 4 — Call Graph Intelligence"])
symbols_router = APIRouter(prefix="/symbols", tags=["Phase 4 — Call Graph Intelligence"])


@scans_router.get("/{scan_id}/call-graph/summary", response_model=CallGraphSummaryResponse)
async def get_call_graph_summary(
    scan_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
) -> CallGraphSummaryResponse:
    repo = CallGraphRepository(session)
    summary = await repo.get_summary(scan_id)
    return CallGraphSummaryResponse(**summary)


@scans_router.get("/{scan_id}/call-graph/sites", response_model=CallSiteListResponse)
async def list_call_sites(
    scan_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> CallSiteListResponse:
    repo = CallGraphRepository(session)
    sites, total = await repo.list_call_sites(scan_id=scan_id, limit=limit, offset=offset)
    return CallSiteListResponse(
        call_sites=[CallSiteResponse.model_validate(s) for s in sites],
        total=total,
        limit=limit,
        offset=offset,
    )


@scans_router.get("/{scan_id}/call-graph/edges", response_model=CallEdgeListResponse)
async def list_call_edges(
    scan_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> CallEdgeListResponse:
    repo = CallGraphRepository(session)
    edges, total = await repo.list_call_edges(scan_id=scan_id, limit=limit, offset=offset)
    return CallEdgeListResponse(
        edges=[CallEdgeResponse.model_validate(e) for e in edges],
        total=total,
        limit=limit,
        offset=offset,
    )


@symbols_router.get("/{symbol_id}/callers", response_model=CallEdgeListResponse)
async def get_symbol_callers(
    symbol_id: str,
    session: AsyncSession = Depends(get_db),
) -> CallEdgeListResponse:
    repo = CallGraphRepository(session)
    edges = await repo.get_callers_for_symbol(symbol_id)
    return CallEdgeListResponse(
        edges=[CallEdgeResponse.model_validate(e) for e in edges],
        total=len(edges),
        limit=len(edges),
        offset=0,
    )


@symbols_router.get("/{symbol_id}/callees", response_model=CallEdgeListResponse)
async def get_symbol_callees(
    symbol_id: str,
    session: AsyncSession = Depends(get_db),
) -> CallEdgeListResponse:
    repo = CallGraphRepository(session)
    edges = await repo.get_callees_for_symbol(symbol_id)
    return CallEdgeListResponse(
        edges=[CallEdgeResponse.model_validate(e) for e in edges],
        total=len(edges),
        limit=len(edges),
        offset=0,
    )
