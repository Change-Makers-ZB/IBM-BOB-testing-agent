"""
RepositoryService — business logic for Repository management.
"""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import (
    ProjectNotFoundError,
    RepositoryNotFoundError,
    UnsupportedRepositoryError,
)
from app.models.repository import Repository, RepositorySourceType
from app.repositories.project_repository import ProjectRepository
from app.repositories.repository_repository import RepositoryRepository
from app.schemas.repository import RepositoryCreate


class RepositoryService:
    """Orchestrates repository registration and retrieval."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = RepositoryRepository(session)
        self._project_repo = ProjectRepository(session)

    async def register_repository(
        self, project_id: uuid.UUID, data: RepositoryCreate
    ) -> Repository:
        """Register a new repository under a project.

        Raises:
            ProjectNotFoundError: If the project does not exist.
            UnsupportedRepositoryError: If the source type is not yet supported.
        """
        # Verify project exists
        project = await self._project_repo.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(str(project_id))

        # Only LOCAL_DIRECTORY is supported in Phase 1
        if data.source_type != RepositorySourceType.LOCAL_DIRECTORY:
            raise UnsupportedRepositoryError(data.source_type.value)

        return await self._repo.create(
            project_id=project_id,
            name=data.name,
            description=data.description,
            source_type=data.source_type.value,
            local_path=data.local_path,
            remote_url=data.remote_url,
            default_branch=data.default_branch,
        )

    async def get_repository(self, repository_id: uuid.UUID) -> Repository:
        """Return a repository by ID.

        Raises:
            RepositoryNotFoundError: If not found.
        """
        repo = await self._repo.get_by_id(repository_id)
        if repo is None:
            raise RepositoryNotFoundError(str(repository_id))
        return repo

    async def list_repositories(
        self, project_id: uuid.UUID, limit: int = 100, offset: int = 0
    ) -> tuple[list[Repository], int]:
        """Return paginated repositories for a project."""
        project = await self._project_repo.get_by_id(project_id)
        if project is None:
            raise ProjectNotFoundError(str(project_id))
        return await self._repo.list_by_project(project_id, limit=limit, offset=offset)
