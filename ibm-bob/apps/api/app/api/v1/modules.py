"""FastAPI router for Phase 3 module and dependency endpoints."""

from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.repositories.symbol_repository import SymbolRepository
from app.schemas.symbol import DependencyResponse, ModuleResponse

router = APIRouter(prefix="/scans", tags=["Phase 3 — Module Intelligence"])


@router.get("/{scan_id}/modules", response_model=list[ModuleResponse])
async def list_scan_modules(
    scan_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
) -> list[ModuleResponse]:
    repo = SymbolRepository(session)
    mods = await repo.list_modules(scan_id=scan_id)
    return [ModuleResponse.model_validate(m) for m in mods]


@router.get("/{scan_id}/dependencies", response_model=list[DependencyResponse])
async def list_scan_dependencies(
    scan_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
) -> list[DependencyResponse]:
    repo = SymbolRepository(session)
    deps = await repo.list_dependencies(scan_id=scan_id)
    return [DependencyResponse.model_validate(d) for d in deps]
