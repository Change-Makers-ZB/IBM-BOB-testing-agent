"""Scan Pydantic schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import Field

from app.schemas.common import BaseSchema


class ScanCreate(BaseSchema):
    """Request body for initiating a scan."""

    scan_options: dict | None = Field(
        None,
        description="Optional scan configuration overrides",
    )


class ScanStatusResponse(BaseSchema):
    """Scan status (lightweight, for polling)."""

    id: uuid.UUID
    repository_id: uuid.UUID
    status: str
    current_stage: str | None
    progress: int
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class LanguageStatistic(BaseSchema):
    """Language distribution statistic."""

    language: str
    file_count: int
    line_count: int
    percentage: float


class FileClassificationSummary(BaseSchema):
    """Count of files per classification type."""

    source: int = 0
    test: int = 0
    configuration: int = 0
    documentation: int = 0
    asset: int = 0
    generated: int = 0
    dependency: int = 0
    unknown: int = 0


class ScanManifestResponse(BaseSchema):
    """Full scan manifest response."""

    scan_id: uuid.UUID
    repository_id: uuid.UUID
    status: str
    total_files: int
    total_bytes: int
    total_lines: int
    source_files: int
    test_files: int
    configuration_files: int
    documentation_files: int
    ignored_files: int
    binary_files: int
    languages: list[LanguageStatistic]
    classifications: FileClassificationSummary
    scan_duration_seconds: float | None
    started_at: datetime | None
    completed_at: datetime | None


class ScanResponse(BaseSchema):
    """Full scan record response."""

    id: uuid.UUID
    repository_id: uuid.UUID
    status: str
    current_stage: str | None
    progress: int
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ScanListResponse(BaseSchema):
    """List of scans response."""

    items: list[ScanResponse]
    total: int
