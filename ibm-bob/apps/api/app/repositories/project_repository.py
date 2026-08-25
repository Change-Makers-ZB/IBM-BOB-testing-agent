"""
ProjectRepository — database access layer for Project records.

All database operations are isolated here.
Services never use SQLAlchemy directly.
"""

from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project


class ProjectRepository:
    """Data access object for Project entities."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, name: str, description: str | None = None) -> Project:
        """Create and persist a new project."""
        project = Project(name=name, description=description)
        self._session.add(project)
        await self._session.flush()
        await self._session.refresh(project)
        return project

    async def get_by_id(self, project_id: uuid.UUID) -> Project | None:
        """Return a project by its UUID, or None if not found."""
        stmt = select(Project).where(Project.id == str(project_id))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all(self, limit: int = 100, offset: int = 0) -> tuple[list[Project], int]:
        """Return paginated projects and total count."""
        count_stmt = select(func.count()).select_from(Project)
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = select(Project).order_by(Project.created_at.desc()).limit(limit).offset(offset)
        result = await self._session.execute(stmt)
        return list(result.scalars().all()), total

    async def update(
        self,
        project: Project,
        name: str | None = None,
        description: str | None = None,
    ) -> Project:
        """Update project fields."""
        if name is not None:
            project.name = name
        if description is not None:
            project.description = description
        await self._session.flush()
        await self._session.refresh(project)
        return project

    async def delete(self, project: Project) -> None:
        """Delete a project (cascades to repositories/scans)."""
        await self._session.delete(project)
        await self._session.flush()
