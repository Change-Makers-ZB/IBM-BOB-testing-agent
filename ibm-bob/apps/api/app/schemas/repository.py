"""Repository Pydantic schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field, field_validator

from app.models.repository import RepositorySourceType
from app.schemas.common import BaseSchema


class RepositoryCreate(BaseSchema):
    """Request body for registering a repository."""

    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=2000)
    source_type: RepositorySourceType = Field(
        RepositorySourceType.LOCAL_DIRECTORY,
        description="Source type of the repository",
    )
    local_path: str | None = Field(
        None,
        description="Absolute path to a local directory (required for LOCAL_DIRECTORY source)",
    )
    remote_url: str | None = Field(
        None,
        description="Remote URL (for future Git/GitHub/GitLab sources)",
    )
    default_branch: str | None = Field(None, max_length=255)

    @field_validator("local_path")
    @classmethod
    def validate_local_path(cls, v: str | None) -> str | None:
        if v is not None and len(v) > 4096:
            raise ValueError("local_path is too long")
        return v


class RepositoryResponse(BaseSchema):
    """Full repository response."""

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    description: str | None
    source_type: str
    local_path: str | None
    remote_url: str | None
    default_branch: str | None
    scan_count: int = 0
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm_with_count(cls, repo) -> "RepositoryResponse":
        return cls(
            id=repo.id,
            project_id=repo.project_id,
            name=repo.name,
            description=repo.description,
            source_type=repo.source_type,
            local_path=repo.local_path,
            remote_url=repo.remote_url,
            default_branch=repo.default_branch,
            scan_count=len(repo.scans) if repo.scans else 0,
            created_at=repo.created_at,
            updated_at=repo.updated_at,
        )


class RepositoryListResponse(BaseSchema):
    """List of repositories response."""

    items: list[RepositoryResponse]
    total: int
