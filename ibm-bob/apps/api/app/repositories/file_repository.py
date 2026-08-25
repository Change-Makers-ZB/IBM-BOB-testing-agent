"""
FileRepository — database access for FileRecord records.
"""

from __future__ import annotations

import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.file_record import FileRecord


class FileRepository:
    """Data access object for FileRecord entities."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def bulk_create(self, file_records: list[FileRecord]) -> None:
        """Bulk insert file records for a scan."""
        self._session.add_all(file_records)
        await self._session.flush()

    async def list_by_scan(
        self, scan_id: uuid.UUID, limit: int = 1000, offset: int = 0
    ) -> list[FileRecord]:
        stmt = (
            select(FileRecord)
            .where(FileRecord.scan_id == str(scan_id))
            .order_by(FileRecord.relative_path)
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def delete_by_scan(self, scan_id: uuid.UUID) -> None:
        """Delete all file records for a scan (used when re-scanning)."""
        stmt = delete(FileRecord).where(FileRecord.scan_id == str(scan_id))
        await self._session.execute(stmt)
        await self._session.flush()
