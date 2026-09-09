"""
REST API endpoints for Universal Phase Report and Download System.
"""

from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.reports.engine.definitions import UniversalPhaseReportData
from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_providers import PhaseReportProviderFactory
from app.reports.engine.registry import PhaseRegistry
from app.repositories.phase_report_repository import PhaseReportRepository

router = APIRouter()


def _parse_phase_number(phase_id: str) -> int:
    """Helper to convert phase_id strings like '1', 'PHASE_01', 'phase-1' to integer phase number."""
    if phase_id.isdigit():
        return int(phase_id)
    match = re.search(r"\d+", phase_id)
    if match:
        return int(match.group(0))
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid phase_id identifier: '{phase_id}'")


def _sanitize_path_input(path_str: str) -> str:
    """Blocks path traversal metacharacters."""
    if ".." in path_str or "/" in path_str or "\\" in path_str:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Path traversal characters are prohibited.")
    return path_str


async def _get_scan_manifest_for_project(
    project_id: str, scan_id: str | None, db: AsyncSession
) -> tuple[str | None, dict[str, Any] | None]:
    """Retrieves real scan ID and real scan manifest from DB for a given project/scan."""
    import uuid

    from app.repositories.repository_repository import RepositoryRepository
    from app.repositories.scan_repository import ScanRepository

    scan_repo = ScanRepository(db)

    if scan_id:
        try:
            scan_uuid = uuid.UUID(scan_id)
            scan = await scan_repo.get_by_id(scan_uuid)
            if scan and scan.manifest:
                return str(scan.id), scan.manifest
        except ValueError:
            pass

    # Fallback to finding latest completed scan for project repositories
    repo_repo = RepositoryRepository(db)
    try:
        proj_uuid = uuid.UUID(project_id)
        repos, _ = await repo_repo.list_by_project(proj_uuid)
        for r in repos:
            scans, _ = await scan_repo.list_by_repository(r.id, limit=5)
            completed = [s for s in scans if s.status == "completed" and s.manifest]
            if completed:
                return str(completed[0].id), completed[0].manifest
    except ValueError:
        pass

    return scan_id, None


@router.get(
    "/projects/{project_id}/phases",
    summary="List all 18 IBM BOB Phase summaries and completion statuses",
)
async def list_project_phases(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get completion dashboard list for all 18 IBM BOB phases for a given project."""
    repo = PhaseReportRepository(db)
    all_defs = PhaseRegistry.list_all()
    results = []

    for defn in all_defs:
        latest = await repo.get_latest_report(project_id, defn.phase_number)
        if latest:
            score = latest.completion_score
            status_val = latest.status
            last_ver = latest.generated_at.strftime("%Y-%m-%d %H:%M:%S UTC")
        else:
            # Build current report on demand
            provider = PhaseReportProviderFactory.get_provider(defn.phase_number)
            rep_data = provider.build_report(project_id)
            score = rep_data.completion.overall
            status_val = rep_data.status.value if hasattr(rep_data.status, 'value') else str(rep_data.status)
            last_ver = rep_data.generated_at

        results.append({
            "phase_number": defn.phase_number,
            "phase_id": defn.phase_id,
            "name": defn.name,
            "short_name": defn.short_name,
            "category": defn.category,
            "status": status_val,
            "completion_score": score,
            "capabilities_count": len(defn.capabilities),
            "last_verified": last_ver,
        })

    return {"project_id": project_id, "total_phases": len(results), "phases": results}


@router.get(
    "/projects/{project_id}/phases/{phase_id}",
    summary="Get Phase definition and completion status",
)
async def get_phase_status(
    project_id: str,
    phase_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get status and details for a specific phase."""
    p_num = _parse_phase_number(phase_id)
    defn = PhaseRegistry.get_by_number(p_num)
    if not defn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Phase {p_num} not found")

    repo = PhaseReportRepository(db)
    latest = await repo.get_latest_report(project_id, p_num)
    if not latest:
        provider = PhaseReportProviderFactory.get_provider(p_num)
        rep_data = provider.build_report(project_id)
        latest = await repo.save_report(rep_data)

    return {
        "project_id": project_id,
        "phase": defn.model_dump(),
        "report_id": latest.report_id,
        "status": latest.status,
        "completion_score": latest.completion_score,
        "version": latest.version,
        "generated_at": latest.generated_at,
    }


@router.get(
    "/projects/{project_id}/phases/{phase_id}/report",
    summary="Get full Phase Report data (JSON)",
)
async def get_phase_report_json(
    project_id: str,
    phase_id: str,
    scan_id: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Fetch complete UniversalPhaseReportData JSON payload for a phase."""
    p_num = _parse_phase_number(phase_id)
    defn = PhaseRegistry.get_by_number(p_num)
    if not defn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Phase {p_num} not found")

    repo = PhaseReportRepository(db)
    latest = await repo.get_latest_report(project_id, p_num)
    if latest:
        return latest.report_data

    real_scan_id, scan_manifest = await _get_scan_manifest_for_project(project_id, scan_id, db)
    provider = PhaseReportProviderFactory.get_provider(p_num)
    import inspect
    sig = inspect.signature(provider.build_report)
    if "scan_manifest" in sig.parameters:
        rep_data = provider.build_report(project_id, real_scan_id or scan_id, scan_manifest=scan_manifest)
    else:
        rep_data = provider.build_report(project_id, real_scan_id or scan_id)

    rec = await repo.save_report(rep_data)
    return rec.report_data


@router.get(
    "/projects/{project_id}/phases/{phase_id}/report/download",
    summary="Download Phase Report (PDF, HTML, JSON, CSV)",
)
async def download_phase_report(
    project_id: str,
    phase_id: str,
    format: str = Query("pdf", description="Export format: pdf, html, json, csv"),
    scan_id: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Download phase report in requested format with path security and secret redaction."""
    fmt = format.lower().strip()
    if fmt not in ["pdf", "html", "json", "csv"]:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Unsupported format '{format}'. Supported formats: pdf, html, json, csv")

    p_num = _parse_phase_number(phase_id)
    defn = PhaseRegistry.get_by_number(p_num)
    if not defn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Phase {p_num} not found")

    repo = PhaseReportRepository(db)
    latest = await repo.get_latest_report(project_id, p_num)

    if latest:
        rep_data = UniversalPhaseReportData(**latest.report_data)
    else:
        real_scan_id, scan_manifest = await _get_scan_manifest_for_project(project_id, scan_id, db)
        provider = PhaseReportProviderFactory.get_provider(p_num)
        import inspect
        sig = inspect.signature(provider.build_report)
        if "scan_manifest" in sig.parameters:
            rep_data = provider.build_report(project_id, real_scan_id or scan_id, scan_manifest=scan_manifest)
        else:
            rep_data = provider.build_report(project_id, real_scan_id or scan_id)
        await repo.save_report(rep_data)

    filename_base = f"ibm-bob-phase-{p_num:02d}-report"

    if fmt == "json":
        json_str = JsonReportGenerator.generate_json(rep_data)
        return Response(
            content=json_str,
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{filename_base}.json"'},
        )
    elif fmt == "html":
        html_str = HtmlReportGenerator.generate_html(rep_data)
        return Response(
            content=html_str,
            media_type="text/html",
            headers={"Content-Disposition": f'inline; filename="{filename_base}.html"'},
        )
    elif fmt == "csv":
        csv_str = CsvReportGenerator.generate_combined_csv(rep_data)
        return Response(
            content=csv_str,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename_base}.csv"'},
        )
    else:  # pdf
        pdf_bytes = PdfReportGenerator.generate_pdf(rep_data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename_base}.pdf"'},
        )


@router.get(
    "/projects/{project_id}/phases/{phase_id}/reports/history",
    summary="Get Phase Report version history",
)
async def get_phase_report_history(
    project_id: str,
    phase_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve version history of generated phase reports."""
    p_num = _parse_phase_number(phase_id)
    repo = PhaseReportRepository(db)
    records = await repo.get_report_history(project_id, p_num)

    history = []
    for r in records:
        history.append({
            "report_id": r.report_id,
            "version": r.version,
            "status": r.status,
            "completion_score": r.completion_score,
            "generated_at": r.generated_at,
            "checksum_sha256": r.checksum_sha256,
        })
    return {"project_id": project_id, "phase_number": p_num, "history": history}


@router.get(
    "/projects/{project_id}/phases/{phase_id}/reports/{report_id}",
    summary="Get specific historical Phase Report version",
)
async def get_historical_phase_report(
    project_id: str,
    phase_id: str,
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """View content of a specific historical report version."""
    _sanitize_path_input(report_id)
    repo = PhaseReportRepository(db)
    record = await repo.get_report_by_id(report_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Report version {report_id} not found")
    return record.report_data


@router.post(
    "/projects/{project_id}/phases/{phase_id}/report/regenerate",
    summary="Regenerate Phase Report with latest evidence",
)
async def regenerate_phase_report(
    project_id: str,
    phase_id: str,
    scan_id: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Trigger fresh evidence collection and create a new report version."""
    p_num = _parse_phase_number(phase_id)
    provider = PhaseReportProviderFactory.get_provider(p_num)
    rep_data = provider.build_report(project_id, scan_id)

    repo = PhaseReportRepository(db)
    new_record = await repo.save_report(rep_data)

    return {
        "message": f"Successfully regenerated Phase {p_num} report",
        "report_id": new_record.report_id,
        "version": new_record.version,
        "status": new_record.status,
        "completion_score": new_record.completion_score,
    }
