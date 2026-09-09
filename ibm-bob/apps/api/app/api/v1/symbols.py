"""FastAPI router for Phase 3 symbol intelligence endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.repositories.symbol_repository import SymbolRepository
from app.schemas.symbol import (
    ResolutionSummaryResponse,
    SymbolListResponse,
    SymbolReferenceResponse,
    SymbolResponse,
)

router = APIRouter(prefix="/symbols", tags=["Phase 3 — Symbol Intelligence"])
scans_router = APIRouter(prefix="/scans", tags=["Phase 3 — Symbol Intelligence"])


@scans_router.get("/{scan_id}/symbols", response_model=SymbolListResponse)
async def list_symbols(
    scan_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> SymbolListResponse:
    repo = SymbolRepository(session)
    syms, total = await repo.search_symbols(scan_id=scan_id, limit=limit, offset=offset)
    return SymbolListResponse(symbols=[SymbolResponse.model_validate(s) for s in syms], total=total, limit=limit, offset=offset)


@scans_router.get("/{scan_id}/symbols/search", response_model=SymbolListResponse)
async def search_symbols(
    scan_id: uuid.UUID,
    q: str = Query(..., min_length=1),
    symbol_kind: str | None = Query(default=None),
    language: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> SymbolListResponse:
    repo = SymbolRepository(session)
    syms, total = await repo.search_symbols(scan_id=scan_id, query=q, symbol_kind=symbol_kind, language=language, limit=limit, offset=offset)
    return SymbolListResponse(symbols=[SymbolResponse.model_validate(s) for s in syms], total=total, limit=limit, offset=offset)


@scans_router.get("/{scan_id}/resolution-summary", response_model=ResolutionSummaryResponse)
async def get_resolution_summary(
    scan_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
) -> ResolutionSummaryResponse:
    repo = SymbolRepository(session)
    summary = await repo.get_resolution_summary(scan_id=scan_id)
    return ResolutionSummaryResponse(**summary)


@router.get("/{symbol_id}", response_model=SymbolResponse)
async def get_symbol_by_id(
    symbol_id: str,
    session: AsyncSession = Depends(get_db),
) -> SymbolResponse:
    repo = SymbolRepository(session)
    sym = await repo.get_symbol_by_id(symbol_id)
    if not sym:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Symbol not found")
    return SymbolResponse.model_validate(sym)


@router.get("/{symbol_id}/references", response_model=list[SymbolReferenceResponse])
async def get_symbol_references(
    symbol_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[SymbolReferenceResponse]:
    repo = SymbolRepository(session)
    refs = await repo.get_symbol_references(symbol_id=symbol_id, limit=limit, offset=offset)
    return [SymbolReferenceResponse.model_validate(r) for r in refs]
