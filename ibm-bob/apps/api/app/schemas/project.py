"""Project Pydantic schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field

from app.schemas.common import BaseSchema


class ProjectCreate(BaseSchema):
    """Request body for creating a project."""

    name: str = Field(..., min_length=1, max_length=255, description="Project name")
    description: str | None = Field(None, max_length=2000, description="Optional description")


class ProjectUpdate(BaseSchema):
    """Request body for updating a project (partial update)."""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=2000)


class ProjectResponse(BaseSchema):
    """Full project response."""

    id: uuid.UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime
    repository_count: int = 0

    @classmethod
    def from_orm_with_count(cls, project) -> "ProjectResponse":
        return cls(
            id=project.id,
            name=project.name,
            description=project.description,
            created_at=project.created_at,
            updated_at=project.updated_at,
            repository_count=len(project.repositories) if project.repositories else 0,
        )


class ProjectListResponse(BaseSchema):
    """List of projects response."""

    items: list[ProjectResponse]
    total: int
