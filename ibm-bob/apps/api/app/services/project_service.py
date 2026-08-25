"""
ProjectService — business logic for Project management.
"""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import ProjectNotFoundError
from app.models.project import Project
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    """Orchestrates project creation and management."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = ProjectRepository(session)

    async def create_project(self, data: ProjectCreate) -> Project:
        """Create a new project."""
        return await self._repo.create(name=data.name, description=data.description)

    async def get_project(self, project_id: uuid.UUID) -> Project:
        """Return a project by ID.

        Raises:
            ProjectNotFoundError: If not found.
        """
        project = await self._repo.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(str(project_id))
        return project

    async def list_projects(
        self, limit: int = 100, offset: int = 0
    ) -> tuple[list[Project], int]:
        """Return paginated projects."""
        return await self._repo.list_all(limit=limit, offset=offset)

    async def update_project(self, project_id: uuid.UUID, data: ProjectUpdate) -> Project:
        """Update a project's fields."""
        project = await self.get_project(project_id)
        return await self._repo.update(
            project,
            name=data.name,
            description=data.description,
        )

    async def delete_project(self, project_id: uuid.UUID) -> None:
        """Delete a project and all its associated data."""
        project = await self.get_project(project_id)
        await self._repo.delete(project)
