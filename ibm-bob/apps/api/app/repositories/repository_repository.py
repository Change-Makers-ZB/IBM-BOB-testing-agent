"""
RepositoryRepository — database access for Repository records.
"""

from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.repository import Repository


class RepositoryRepository:
    """Data access object for Repository entities."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        project_id: uuid.UUID,
        name: str,
        description: str | None,
        source_type: str,
        local_path: str | None = None,
        remote_url: str | None = None,
        default_branch: str | None = None,
    ) -> Repository:
        """Create and persist a new repository."""
        repo = Repository(
            project_id=str(project_id),
            name=name,
            description=description,
            source_type=source_type,
            local_path=local_path,
            remote_url=remote_url,
            default_branch=default_branch,
        )
        self._session.add(repo)
        await self._session.flush()
        await self._session.refresh(repo)
        return repo

    async def get_by_id(self, repository_id: uuid.UUID) -> Repository | None:
        stmt = select(Repository).where(Repository.id == str(repository_id))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_project(
        self, project_id: uuid.UUID, limit: int = 100, offset: int = 0
    ) -> tuple[list[Repository], int]:
        count_stmt = (
            select(func.count())
            .select_from(Repository)
            .where(Repository.project_id == str(project_id))
        )
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(Repository)
            .where(Repository.project_id == str(project_id))
            .order_by(Repository.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all()), total

    async def delete(self, repository: Repository) -> None:
        await self._session.delete(repository)
        await self._session.flush()
