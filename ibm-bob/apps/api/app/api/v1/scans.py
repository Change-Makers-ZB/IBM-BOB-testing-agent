"""
Scan API routes.

POST /api/v1/repositories/{repository_id}/scans
GET  /api/v1/scans/{scan_id}
GET  /api/v1/scans/{scan_id}/status
GET  /api/v1/scans/{scan_id}/manifest
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.schemas.scan import (
    ScanListResponse,
    ScanManifestResponse,
    ScanResponse,
    ScanStatusResponse,
)
from app.services.scan_service import ScanService

router = APIRouter()


@router.post(
    "/repositories/{repository_id}/scans",
    response_model=ScanResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Initiate a repository scan",
    description=(
        "Creates a scan job and starts the ingestion pipeline in the background. "
        "Returns immediately with scan ID and QUEUED status."
    ),
)
async def create_scan(
    repository_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> ScanResponse:
    service = ScanService(db)
    scan = await service.create_scan(repository_id)

    # Schedule background execution after response is sent and request session is committed.
    # BackgroundTasks runs after the response, guaranteeing the scan row is visible to run_scan.
    background_tasks.add_task(service.run_scan, scan.id)

    return ScanResponse(
        id=scan.id,
        repository_id=scan.repository_id,
        status=scan.status,
        current_stage=scan.current_stage,
        progress=scan.progress,
        error_message=scan.error_message,
        started_at=scan.started_at,
        completed_at=scan.completed_at,
        created_at=scan.created_at,
        updated_at=scan.updated_at,
    )


@router.get(
    "/repositories/{repository_id}/scans",
    response_model=ScanListResponse,
    summary="List scans for a repository",
)
async def list_scans_by_repository(
    repository_id: uuid.UUID,
    limit: int = 20,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> ScanListResponse:
    service = ScanService(db)
    scans, total = await service.list_scans_by_repository(repository_id, limit=limit, offset=offset)
    return ScanListResponse(
        items=[
            ScanResponse(
                id=s.id,
                repository_id=s.repository_id,
                status=s.status,
                current_stage=s.current_stage,
                progress=s.progress,
                error_message=s.error_message,
                started_at=s.started_at,
                completed_at=s.completed_at,
                created_at=s.created_at,
                updated_at=s.updated_at,
            )
            for s in scans
        ],
        total=total,
    )


@router.get(
    "/scans",
    response_model=ScanListResponse,
    summary="List all scans",
)
async def list_all_scans(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
) -> ScanListResponse:
    service = ScanService(db)
    scans, total = await service.list_scans(limit=limit, offset=offset)
    return ScanListResponse(
        items=[
            ScanResponse(
                id=s.id,
                repository_id=s.repository_id,
                status=s.status,
                current_stage=s.current_stage,
                progress=s.progress,
                error_message=s.error_message,
                started_at=s.started_at,
                completed_at=s.completed_at,
                created_at=s.created_at,
                updated_at=s.updated_at,
            )
            for s in scans
        ],
        total=total,
    )



@router.get(
    "/scans/{scan_id}",
    response_model=ScanResponse,
    summary="Get a scan by ID",
)
async def get_scan(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ScanResponse:
    service = ScanService(db)
    scan = await service.get_scan(scan_id)
    return ScanResponse(
        id=scan.id,
        repository_id=scan.repository_id,
        status=scan.status,
        current_stage=scan.current_stage,
        progress=scan.progress,
        error_message=scan.error_message,
        started_at=scan.started_at,
        completed_at=scan.completed_at,
        created_at=scan.created_at,
        updated_at=scan.updated_at,
    )


@router.get(
    "/scans/{scan_id}/status",
    response_model=ScanStatusResponse,
    summary="Get scan status (lightweight polling endpoint)",
)
async def get_scan_status(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ScanStatusResponse:
    service = ScanService(db)
    scan = await service.get_scan(scan_id)
    return ScanStatusResponse(
        id=scan.id,
        repository_id=scan.repository_id,
        status=scan.status,
        current_stage=scan.current_stage,
        progress=scan.progress,
        error_message=scan.error_message,
        started_at=scan.started_at,
        completed_at=scan.completed_at,
        created_at=scan.created_at,
        updated_at=scan.updated_at,
    )


@router.get(
    "/scans/{scan_id}/manifest",
    response_model=ScanManifestResponse,
    summary="Get the repository manifest for a completed scan",
)
async def get_scan_manifest(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ScanManifestResponse:
    service = ScanService(db)
    return await service.get_scan_manifest(scan_id)
