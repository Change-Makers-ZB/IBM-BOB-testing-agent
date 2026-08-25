"""
Repository API routes.

POST /api/v1/projects/{project_id}/repositories
GET  /api/v1/projects/{project_id}/repositories
GET  /api/v1/repositories/{repository_id}
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.schemas.repository import (
    RepositoryCreate,
    RepositoryListResponse,
    RepositoryResponse,
)
from app.services.repository_service import RepositoryService

router = APIRouter()


@router.post(
    "/projects/{project_id}/repositories",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a repository under a project",
)
async def register_repository(
    project_id: uuid.UUID,
    data: RepositoryCreate,
    db: AsyncSession = Depends(get_db),
) -> RepositoryResponse:
    service = RepositoryService(db)
    repo = await service.register_repository(project_id, data)
    return RepositoryResponse.from_orm_with_count(repo)


@router.get(
    "/projects/{project_id}/repositories",
    response_model=RepositoryListResponse,
    summary="List repositories for a project",
)
async def list_repositories(
    project_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> RepositoryListResponse:
    service = RepositoryService(db)
    repos, total = await service.list_repositories(project_id, limit=limit, offset=offset)
    return RepositoryListResponse(
        items=[RepositoryResponse.from_orm_with_count(r) for r in repos],
        total=total,
    )


@router.get(
    "/repositories/{repository_id}",
    response_model=RepositoryResponse,
    summary="Get a repository by ID",
)
async def get_repository(
    repository_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> RepositoryResponse:
    service = RepositoryService(db)
    repo = await service.get_repository(repository_id)
    return RepositoryResponse.from_orm_with_count(repo)
