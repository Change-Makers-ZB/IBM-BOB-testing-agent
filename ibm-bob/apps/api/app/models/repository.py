"""
Repository ORM model.

A Repository belongs to a Project and represents a source code repository.
It tracks the source type and associated metadata.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

import sqlalchemy as sa
from sqlalchemy import DateTime, ForeignKey, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


class RepositorySourceType(str, Enum):
    """Supported repository source types."""

    LOCAL_DIRECTORY = "local_directory"
    GIT_URL = "git_url"           # Phase 2+
    GITHUB = "github"             # Phase 2+
    GITLAB = "gitlab"             # Phase 2+
    BITBUCKET = "bitbucket"       # Phase 2+
    ZIP_UPLOAD = "zip_upload"     # Phase 2+


class Repository(Base):
    """SQLAlchemy model for a repository."""

    __tablename__ = "repositories"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        sa.String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=RepositorySourceType.LOCAL_DIRECTORY.value,
    )
    local_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    remote_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_branch: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="repositories")  # noqa: F821
    scans: Mapped[list["Scan"]] = relationship(  # noqa: F821
        "Scan",
        back_populates="repository",
        cascade="all, delete-orphan",
        lazy="noload",
    )

    def __repr__(self) -> str:
        return f"<Repository id={self.id} name={self.name!r} source={self.source_type}>"
