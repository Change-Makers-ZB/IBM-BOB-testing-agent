"""
ScanRepository — database access for Scan records.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.scan import Scan, ScanStage, ScanStatus


class ScanRepository:
    """Data access object for Scan entities."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, repository_id: uuid.UUID) -> Scan:
        """Create a new scan in QUEUED status."""
        scan = Scan(
            repository_id=str(repository_id),
            status=ScanStatus.QUEUED.value,
        )
        self._session.add(scan)
        await self._session.flush()
        await self._session.refresh(scan)
        return scan

    async def get_by_id(self, scan_id: uuid.UUID) -> Scan | None:
        stmt = select(Scan).where(Scan.id == str(scan_id))
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_repository(
        self, repository_id: uuid.UUID, limit: int = 20, offset: int = 0
    ) -> tuple[list[Scan], int]:
        count_stmt = (
            select(func.count())
            .select_from(Scan)
            .where(Scan.repository_id == str(repository_id))
        )
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(Scan)
            .where(Scan.repository_id == str(repository_id))
            .order_by(Scan.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all()), total

    async def list_all(self, limit: int = 50, offset: int = 0) -> tuple[list[Scan], int]:
        """List all scans ordered by creation date descending."""
        count_stmt = select(func.count()).select_from(Scan)
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(Scan)
            .order_by(Scan.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all()), total


    async def update_status(
        self,
        scan: Scan,
        status: ScanStatus,
        stage: ScanStage | None = None,
        progress: int | None = None,
        error_message: str | None = None,
    ) -> Scan:
        """Update scan status, stage, and progress."""
        scan.status = status.value
        if stage is not None:
            scan.current_stage = stage.value
        if progress is not None:
            scan.progress = progress
        if error_message is not None:
            scan.error_message = error_message
        if status == ScanStatus.RUNNING and scan.started_at is None:
            scan.started_at = datetime.now(timezone.utc)
        if status in (ScanStatus.COMPLETED, ScanStatus.FAILED, ScanStatus.CANCELLED):
            scan.completed_at = datetime.now(timezone.utc)
        await self._session.flush()
        await self._session.refresh(scan)
        return scan

    async def save_manifest(self, scan: Scan, manifest_data: dict) -> Scan:
        """Persist the manifest JSON to the scan record."""
        scan.manifest = manifest_data
        await self._session.flush()
        await self._session.refresh(scan)
        return scan
