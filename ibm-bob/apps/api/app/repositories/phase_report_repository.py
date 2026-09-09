"""
Database Repository for Phase Reports.
"""

from __future__ import annotations

import datetime
import hashlib
import json

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.phase_report import PhaseReportRecord
from app.reports.engine.definitions import UniversalPhaseReportData


class PhaseReportRepository:
    """Repository handling persistence, querying, and versioning of Phase Reports."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_report(self, report_data: UniversalPhaseReportData) -> PhaseReportRecord:
        data_json = report_data.model_dump()
        payload_str = json.dumps(data_json, sort_keys=True)
        checksum = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()

        # Check existing version count for this project + phase
        stmt = select(PhaseReportRecord).where(
            PhaseReportRecord.project_id == report_data.project_id,
            PhaseReportRecord.phase_number == report_data.phase_number,
        ).order_by(desc(PhaseReportRecord.generated_at))
        result = await self.db.execute(stmt)
        existing = result.scalars().all()

        new_ver_num = len(existing) + 1
        version_str = f"1.{new_ver_num - 1}" if new_ver_num > 1 else "1.0"
        report_data.report_version = version_str

        import uuid
        rid = report_data.report_id
        if new_ver_num > 1:
            rid = f"{rid}_v{new_ver_num}_{uuid.uuid4().hex[:4]}"

        record = PhaseReportRecord(
            report_id=rid,
            project_id=report_data.project_id,
            phase_id=report_data.phase_id,
            phase_number=report_data.phase_number,
            scan_id=report_data.scan_id,
            version=version_str,
            status=report_data.status.value if hasattr(report_data.status, 'value') else str(report_data.status),
            completion_score=report_data.completion.overall,
            generated_at=datetime.datetime.utcnow(),
            source_revision=report_data.source_revision,
            checksum_sha256=checksum,
            report_data=data_json,
        )

        self.db.add(record)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def get_latest_report(self, project_id: str, phase_number: int) -> PhaseReportRecord | None:
        stmt = select(PhaseReportRecord).where(
            PhaseReportRecord.project_id == project_id,
            PhaseReportRecord.phase_number == phase_number,
        ).order_by(desc(PhaseReportRecord.generated_at)).limit(1)

        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_report_by_id(self, report_id: str) -> PhaseReportRecord | None:
        stmt = select(PhaseReportRecord).where(PhaseReportRecord.report_id == report_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_report_history(self, project_id: str, phase_number: int) -> list[PhaseReportRecord]:
        stmt = select(PhaseReportRecord).where(
            PhaseReportRecord.project_id == project_id,
            PhaseReportRecord.phase_number == phase_number,
        ).order_by(desc(PhaseReportRecord.generated_at))

        result = await self.db.execute(stmt)
        return list(result.scalars().all())
