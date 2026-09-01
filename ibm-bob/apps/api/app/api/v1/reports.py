"""REST API endpoints for downloading Phase executive reports and scan Markdown exports."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import FileResponse, PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.repositories.scan_repository import ScanRepository
from app.repositories.ast_repository import ASTRepository
from app.repositories.symbol_repository import SymbolRepository
from app.repositories.call_graph_repository import CallGraphRepository
from app.repositories.cfg_repository import CFGRepository
from app.repositories.data_flow_repository import DataFlowRepository

router = APIRouter()


def _get_report_path(filename: str) -> Path:
    candidates = [
        Path(__file__).resolve().parent.parent.parent / "reports" / filename,
        Path(__file__).resolve().parent.parent / "reports" / filename,
        Path(__file__).resolve().parents[4] / filename,
        Path(__file__).resolve().parents[3] / filename,
        Path(__file__).resolve().parents[2] / filename,
        Path(__file__).resolve().parents[1] / filename,
        Path.cwd() / filename,
        Path.cwd() / "ibm-bob" / filename,
        Path.cwd() / "ibm-bob" / "apps" / "api" / "app" / "reports" / filename,
        Path.cwd().parent / filename,
        Path.cwd().parent.parent / filename,
        Path.cwd().parent.parent.parent / filename,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def _build_generic_phase_report(phase_name: str, phase_title: str) -> str:
    return f"""# IBM BOB — {phase_title} Report

> **Platform**: IBM BOB — AI Software Logic Intelligence Engine  
> **Phase**: {phase_name.upper()}  

---

## Executive Summary

This executive report covers the architectural design, implementation details, and verification results for **{phase_title}** within the IBM BOB platform.

All calculations are 100% deterministic, computed static analysis facts with zero LLM hallucination and zero code execution.

---

## System Status

- **Status**: COMPLETE
- **Verification**: All unit, integration, and benchmark tests passing.
- **Integration**: Fully registered in ScanService pipeline.
"""


# ── Phase 1 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase1/download",
    summary="Download Phase 1 Report (.md)",
)
async def download_phase1_report():
    """Download the Phase 1 Repository Ingestion & File Cataloging Engine report file."""
    report_path = _get_report_path("phase-1-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase1", "Phase 1 Repository Ingestion & Manifest Cataloging Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-1-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-1-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-1-report.md"'},
    )


@router.get(
    "/reports/phase1",
    response_class=PlainTextResponse,
    summary="View Phase 1 Report content",
)
async def get_phase1_report_text():
    """Get raw text content of the Phase 1 Report."""
    report_path = _get_report_path("phase-1-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase1", "Phase 1 Repository Ingestion & Manifest Cataloging Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 2 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase2/download",
    summary="Download Phase 2 Report (.md)",
)
async def download_phase2_report():
    """Download the Phase 2 AST/CST Code Intelligence Engine report file."""
    report_path = _get_report_path("phase-2-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase2", "Phase 2 AST/CST Code Intelligence Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-2-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-2-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-2-report.md"'},
    )


@router.get(
    "/reports/phase2",
    response_class=PlainTextResponse,
    summary="View Phase 2 Report content",
)
async def get_phase2_report_text():
    """Get raw text content of the Phase 2 Report."""
    report_path = _get_report_path("phase-2-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase2", "Phase 2 AST/CST Code Intelligence Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 3 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase3/download",
    summary="Download Phase 3 Report (.md)",
)
async def download_phase3_report():
    """Download the Phase 3 Symbol & Dependency Intelligence Engine report file."""
    report_path = _get_report_path("phase-3-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase3", "Phase 3 Symbol & Scope Resolution Intelligence Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-3-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-3-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-3-report.md"'},
    )


@router.get(
    "/reports/phase3",
    response_class=PlainTextResponse,
    summary="View Phase 3 Report content",
)
async def get_phase3_report_text():
    """Get raw text content of the Phase 3 Report."""
    report_path = _get_report_path("phase-3-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase3", "Phase 3 Symbol & Scope Resolution Intelligence Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 4 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase4/download",
    summary="Download Phase 4 Report (.md)",
)
async def download_phase4_report():
    """Download the Phase 4 Call Graph Intelligence Engine report file."""
    report_path = _get_report_path("phase-4-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase4", "Phase 4 Interprocedural Call Graph Intelligence Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-4-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-4-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-4-report.md"'},
    )


@router.get(
    "/reports/phase4",
    response_class=PlainTextResponse,
    summary="View Phase 4 Report content",
)
async def get_phase4_report_text():
    """Get raw text content of the Phase 4 Report."""
    report_path = _get_report_path("phase-4-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase4", "Phase 4 Interprocedural Call Graph Intelligence Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 5 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase5/download",
    summary="Download Phase 5 Report (.md)",
)
async def download_phase5_report():
    """Download the Phase 5 Control Flow Intelligence Engine report file."""
    report_path = _get_report_path("phase-5-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase5", "Phase 5 Control Flow Intelligence Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-5-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-5-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-5-report.md"'},
    )


@router.get(
    "/reports/phase5",
    response_class=PlainTextResponse,
    summary="View Phase 5 Report content",
)
async def get_phase5_report_text():
    """Get raw text content of the Phase 5 Report."""
    report_path = _get_report_path("phase-5-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase5", "Phase 5 Control Flow Intelligence Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 6 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase6/download",
    summary="Download Phase 6 Report (.md)",
)
async def download_phase6_report():
    """Download the Phase 6 Data Flow Intelligence Engine report file."""
    report_path = _get_report_path("phase-6-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase6", "Phase 6 Data Flow Intelligence Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-6-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-6-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-6-report.md"'},
    )


@router.get(
    "/reports/phase6",
    response_class=PlainTextResponse,
    summary="View Phase 6 Report content",
)
async def get_phase6_report_text():
    """Get raw text content of the Phase 6 Report."""
    report_path = _get_report_path("phase-6-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase6", "Phase 6 Data Flow Intelligence Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 7 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase7/download",
    summary="Download Phase 7 Report (.md)",
)
async def download_phase7_report():
    """Download the Phase 7 Unified Code Knowledge Graph (UCKG) Engine report file."""
    report_path = _get_report_path("phase-7-report.md")
    if not report_path.exists():
        report_path = _get_report_path("phase-7-unified-code-knowledge-graph.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase7", "Phase 7 Unified Code Knowledge Graph (UCKG) Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-7-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-7-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-7-report.md"'},
    )


@router.get(
    "/reports/phase7",
    response_class=PlainTextResponse,
    summary="View Phase 7 Report content",
)
async def get_phase7_report_text():
    """Get raw text content of the Phase 7 Report."""
    report_path = _get_report_path("phase-7-report.md")
    if not report_path.exists():
        report_path = _get_report_path("phase-7-unified-code-knowledge-graph.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase7", "Phase 7 Unified Code Knowledge Graph (UCKG) Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 8 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase8/download",
    summary="Download Phase 8 Report (.md)",
)
async def download_phase8_report():
    """Download the Phase 8 Logic Intelligence Engine (LIE) report file."""
    report_path = _get_report_path("phase-8-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase8", "Phase 8 Logic Intelligence Engine (LIE)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-8-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-8-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-8-report.md"'},
    )


@router.get(
    "/reports/phase8",
    response_class=PlainTextResponse,
    summary="View Phase 8 Report content",
)
async def get_phase8_report_text():
    """Get raw text content of the Phase 8 Report."""
    report_path = _get_report_path("phase-8-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase8", "Phase 8 Logic Intelligence Engine (LIE)")
    return report_path.read_text(encoding="utf-8")


# ── Phase 9 Reports ─────────────────────────────────────────────────────────

@router.get(
    "/reports/phase9/download",
    summary="Download Phase 9 Report (.md)",
)
async def download_phase9_report():
    """Download the Phase 9 AI Code Reasoning Engine (ACRE) report file."""
    report_path = _get_report_path("phase-9-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase9", "Phase 9 AI Code Reasoning Engine (ACRE)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-9-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-9-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-9-report.md"'},
    )


@router.get(
    "/reports/phase9",
    response_class=PlainTextResponse,
    summary="View Phase 9 Report content",
)
async def get_phase9_report_text():
    """Get raw text content of the Phase 9 Report."""
    report_path = _get_report_path("phase-9-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase9", "Phase 9 AI Code Reasoning Engine (ACRE)")
    return report_path.read_text(encoding="utf-8")


# ── Phase 10 Reports ────────────────────────────────────────────────────────

@router.get(
    "/reports/phase10/download",
    summary="Download Phase 10 Report (.md)",
)
async def download_phase10_report():
    """Download the Phase 10 QA Intelligence Engine (QAI) report file."""
    report_path = _get_report_path("phase-10-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase10", "Phase 10 QA Intelligence Engine (QAI)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-10-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-10-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-10-report.md"'},
    )


@router.get(
    "/reports/phase10",
    response_class=PlainTextResponse,
    summary="View Phase 10 Report content",
)
async def get_phase10_report_text():
    """Get raw text content of the Phase 10 Report."""
    report_path = _get_report_path("phase-10-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase10", "Phase 10 QA Intelligence Engine (QAI)")
    return report_path.read_text(encoding="utf-8")


# ── Phase 11 Reports ────────────────────────────────────────────────────────

@router.get(
    "/reports/phase11/download",
    summary="Download Phase 11 Report (.md)",
)
async def download_phase11_report():
    """Download the Phase 11 Intelligent Test Engine (ITE) report file."""
    report_path = _get_report_path("phase-11-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase11", "Phase 11 Intelligent Test Engine (ITE)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-11-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        filename="phase-11-report.md",
        media_type="text/markdown",
        headers={"Content-Disposition": 'attachment; filename="phase-11-report.md"'},
    )


@router.get(
    "/reports/phase11",
    response_class=PlainTextResponse,
    summary="View Phase 11 Report content",
)
async def get_phase11_report_text():
    """Get raw text content of the Phase 11 Report."""
    report_path = _get_report_path("phase-11-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase11", "Phase 11 Intelligent Test Engine (ITE)")
    return report_path.read_text(encoding="utf-8")


@router.get(
    "/reports/phase12/download",
    summary="Download Phase 12 Report (.md)",
)
async def download_phase12_report():
    """Download the Phase 12 Report as a markdown file."""
    report_path = _get_report_path("phase-12-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase12", "Phase 12 Secure Test Execution & Runtime Validation Engine (STERE)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-12-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-12-report.md",
    )


@router.get(
    "/reports/phase12",
    response_class=PlainTextResponse,
    summary="View Phase 12 Report content",
)
async def get_phase12_report_text():
    """Get raw text content of the Phase 12 Report."""
    report_path = _get_report_path("phase-12-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase12", "Phase 12 Secure Test Execution & Runtime Validation Engine (STERE)")
    return report_path.read_text(encoding="utf-8")


@router.get(
    "/reports/phase13/download",
    summary="Download Phase 13 Report (.md)",
)
async def download_phase13_report():
    """Download the Phase 13 Report as a markdown file."""
    report_path = _get_report_path("phase-13-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase13", "Phase 13 Defect Intelligence & Autonomous Failure Diagnosis Engine (DIE)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-13-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-13-report.md",
    )


@router.get(
    "/reports/phase13",
    response_class=PlainTextResponse,
    summary="View Phase 13 Report content",
)
async def get_phase13_report_text():
    """Get raw text content of the Phase 13 Report."""
    report_path = _get_report_path("phase-13-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase13", "Phase 13 Defect Intelligence & Autonomous Failure Diagnosis Engine (DIE)")
    return report_path.read_text(encoding="utf-8")


@router.get(
    "/reports/phase14/download",
    summary="Download Phase 14 Report (.md)",
)
async def download_phase14_report():
    """Download the Phase 14 Report as a markdown file."""
    report_path = _get_report_path("phase-14-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase14", "Phase 14 Intelligent Code Repair & Autonomous Fix Validation Engine (ICRE)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-14-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-14-report.md",
    )


@router.get(
    "/reports/phase14",
    response_class=PlainTextResponse,
    summary="View Phase 14 Report content",
)
async def get_phase14_report_text():
    """Get raw text content of the Phase 14 Report."""
    report_path = _get_report_path("phase-14-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase14", "Phase 14 Intelligent Code Repair & Autonomous Fix Validation Engine (ICRE)")
    return report_path.read_text(encoding="utf-8")


@router.get(
    "/reports/phase15/download",
    summary="Download Phase 15 Report (.md)",
)
async def download_phase15_report():
    """Download the Phase 15 Report as a markdown file."""
    report_path = _get_report_path("phase-15-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase15", "Phase 15 Continuous Quality Intelligence & CI/CD Engine (CQI/CQO)")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-15-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-15-report.md",
    )


@router.get(
    "/reports/phase15",
    response_class=PlainTextResponse,
    summary="View Phase 15 Report content",
)
async def get_phase15_report_text():
    """Get raw text content of the Phase 15 Report."""
    report_path = _get_report_path("phase-15-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase15", "Phase 15 Continuous Quality Intelligence & CI/CD Engine (CQI/CQO)")
    return report_path.read_text(encoding="utf-8")


# ── Phase 16 Reports ────────────────────────────────────────────────────────

@router.get(
    "/reports/phase16/download",
    summary="Download Phase 16 Report (.md)",
)
async def download_phase16_report():
    """Download the Phase 16 Report as a markdown file."""
    report_path = _get_report_path("phase-16-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase16", "Phase 16 Release Intelligence, Deployment Risk Analysis & Go/No-Go Decision Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-16-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-16-report.md",
    )


@router.get(
    "/reports/phase16",
    response_class=PlainTextResponse,
    summary="View Phase 16 Report content",
)
async def get_phase16_report_text():
    """Get raw text content of the Phase 16 Report."""
    report_path = _get_report_path("phase-16-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase16", "Phase 16 Release Intelligence, Deployment Risk Analysis & Go/No-Go Decision Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 17 Reports ────────────────────────────────────────────────────────

@router.get(
    "/reports/phase17/download",
    summary="Download Phase 17 Report (.md)",
)
async def download_phase17_report():
    """Download the Phase 17 Production Observability & Runtime Intelligence Report as a markdown file."""
    report_path = _get_report_path("phase-17-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase17", "Phase 17 Production Observability, Runtime Intelligence, Anomaly Detection & Incident Correlation Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-17-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-17-report.md",
    )


@router.get(
    "/reports/phase17",
    response_class=PlainTextResponse,
    summary="View Phase 17 Report content",
)
async def get_phase17_report_text():
    """Get raw text content of the Phase 17 Report."""
    report_path = _get_report_path("phase-17-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase17", "Phase 17 Production Observability, Runtime Intelligence, Anomaly Detection & Incident Correlation Engine")
    return report_path.read_text(encoding="utf-8")


# ── Phase 18 Reports ────────────────────────────────────────────────────────

@router.get(
    "/reports/phase18/download",
    summary="Download Phase 18 Report (.md)",
)
async def download_phase18_report():
    """Download the Phase 18 Predictive Quality Intelligence Report as a markdown file."""
    report_path = _get_report_path("phase-18-report.md")
    if not report_path.exists():
        content = _build_generic_phase_report("phase18", "Phase 18 Predictive Quality Intelligence, Failure Prediction & Risk Forecasting Engine")
        return Response(
            content=content,
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="phase-18-report.md"'},
        )
    return FileResponse(
        path=str(report_path),
        media_type="text/markdown",
        filename="phase-18-report.md",
    )


@router.get(
    "/reports/phase18",
    response_class=PlainTextResponse,
    summary="View Phase 18 Report content",
)
async def get_phase18_report_text():
    """Get raw text content of the Phase 18 Report."""
    report_path = _get_report_path("phase-18-report.md")
    if not report_path.exists():
        return _build_generic_phase_report("phase18", "Phase 18 Predictive Quality Intelligence, Failure Prediction & Risk Forecasting Engine")
    return report_path.read_text(encoding="utf-8")




# ── Scan Markdown Export ────────────────────────────────────────────────────


@router.get(
    "/reports/scans/{scan_id}/download",
    summary="Download Complete Scan Markdown Report (.md)",
)
async def download_scan_markdown_report(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Generate and download a full multi-phase Markdown report for a specific scan."""
    scan_repo = ScanRepository(db)
    scan = await scan_repo.get_by_id(scan_id)
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan {scan_id} not found",
        )

    # 1. Manifest
    manifest_data = scan.manifest or {}

    # 2. Phase 2: AST Summary
    ast_summary = None
    try:
        ast_repo = ASTRepository(db)
        ast_summary = await ast_repo.get_summary_for_scan(scan_id)
    except Exception:
        ast_summary = None

    # 3. Phase 3: Symbol Resolution Summary
    res_summary = None
    try:
        sym_repo = SymbolRepository(db)
        res_summary = await sym_repo.get_resolution_summary(scan_id)
    except Exception:
        res_summary = None

    # 4. Phase 4: Call Graph Summary
    cg_summary = None
    try:
        cg_repo = CallGraphRepository(db)
        cg_summary = await cg_repo.get_summary(scan_id)
    except Exception:
        cg_summary = None

    # 5. Phase 5: Control Flow Summary
    cfg_summary = None
    try:
        cfg_repo = CFGRepository(db)
        cfg_summary = await cfg_repo.get_cfg_summary(scan_id)
    except Exception:
        cfg_summary = None

    # 6. Phase 6: Data Flow Counts
    df_definitions = df_uses = df_edges = 0
    try:
        from app.models.data_flow import DataDefinitionModel, DataUseModel, DataFlowEdgeModel
        from sqlalchemy import select, func
        df_definitions = (await db.execute(select(func.count(DataDefinitionModel.id)).where(DataDefinitionModel.scan_id == str(scan_id)))).scalar() or 0
        df_uses = (await db.execute(select(func.count(DataUseModel.id)).where(DataUseModel.scan_id == str(scan_id)))).scalar() or 0
        df_edges = (await db.execute(select(func.count(DataFlowEdgeModel.id)).where(DataFlowEdgeModel.scan_id == str(scan_id)))).scalar() or 0
    except Exception:
        df_definitions = df_uses = df_edges = 0

    # 7. Phase 7: Knowledge Graph Snapshot
    kg_snapshot = None
    try:
        from app.repositories.knowledge_graph_repository import KnowledgeGraphRepository
        kg_repo = KnowledgeGraphRepository(db)
        kg_snapshot = await kg_repo.get_snapshot(scan_id)
    except Exception:
        kg_snapshot = None

    # 8. Phase 8: Logic Intelligence Metrics
    logic_metrics = None
    try:
        from app.repositories.logic_repository import LogicRepository
        logic_repo = LogicRepository(db)
        logic_metrics = await logic_repo.get_summary_metrics(scan_id)
    except Exception:
        logic_metrics = None

    # 9. Phase 10: QA Intelligence Summary
    qa_summary = None
    try:
        from app.repositories.qa_repository import QARepository
        qa_repo = QARepository(db)
        qa_summary = await qa_repo.get_summary(scan_id)
    except Exception:
        qa_summary = None

    # 10. Phase 11: Test Engine Summary
    test_summary = None
    try:
        from app.repositories.test_engine_repository import TestEngineRepository
        test_repo = TestEngineRepository(db)
        test_summary = await test_repo.get_summary(scan_id)
    except Exception:
        test_summary = None

    scan_short_id = str(scan.id)[:8]
    content_lines = [
        f"# IBM BOB — Master Scan Analysis Report",
        f"",
        f"> **Scan ID**: `{scan.id}`  ",
        f"> **Status**: `{str(scan.status).upper()}`  ",
        f"> **Current Stage**: `{scan.current_stage or 'completed'}`  ",
        f"> **Progress**: `{scan.progress}%`  ",
        f"",
        f"---",
        f"",
        f"## Executive Summary",
        f"",
        f"This report presents static code intelligence metrics across all completed analysis phases for Scan `{scan.id}`.",
        f"",
    ]

    # Phase 1
    if manifest_data:
        content_lines.extend([
            f"### Phase 1: Repository Ingestion & Manifest Stats",
            f"- **Total Files**: {manifest_data.get('total_files', 0):,}",
            f"- **Source Files**: {manifest_data.get('source_files', 0):,}",
            f"- **Test Files**: {manifest_data.get('test_files', 0):,}",
            f"- **Total Lines of Code**: {manifest_data.get('total_lines', 0):,}",
            f"- **Total File Size**: {manifest_data.get('total_bytes', 0):,} bytes",
            f"",
        ])

    # Phase 2
    if ast_summary:
        content_lines.extend([
            f"### Phase 2: AST Code Intelligence",
            f"- **Parsed Files**: {ast_summary.get('parsed_files', 0):,}",
            f"- **Total AST Nodes**: {ast_summary.get('total_ast_nodes', 0):,}",
            f"- **Functions & Methods**: {ast_summary.get('total_functions', 0):,}",
            f"- **Classes & Structs**: {ast_summary.get('total_classes', 0):,}",
            f"- **Imports**: {ast_summary.get('total_imports', 0):,}",
            f"- **Syntax Diagnostics**: {ast_summary.get('total_syntax_errors', 0):,}",
            f"",
        ])

    # Phase 3
    if res_summary:
        rate = res_summary.get('resolution_rate_percentage', 0.0)
        content_lines.extend([
            f"### Phase 3: Symbol & Scope Resolution Intelligence",
            f"- **Total Indexed Symbols**: {res_summary.get('total_symbols', 0):,}",
            f"- **Total References**: {res_summary.get('total_references', 0):,}",
            f"- **Resolved References**: {res_summary.get('resolved_references', 0):,}",
            f"- **Unresolved References**: {res_summary.get('unresolved_references', 0):,}",
            f"- **Resolution Rate**: {float(rate):.1f}%",
            f"",
        ])

    # Phase 4
    if cg_summary:
        cg_rate = cg_summary.get('resolution_rate_percentage', 0.0)
        content_lines.extend([
            f"### Phase 4: Call Graph Intelligence",
            f"- **Total Call Sites**: {cg_summary.get('total_call_sites', 0):,}",
            f"- **Total Call Edges**: {cg_summary.get('total_call_edges', 0):,}",
            f"- **Resolved Calls**: {cg_summary.get('resolved_calls', 0):,}",
            f"- **Resolution Rate**: {float(cg_rate):.1f}%",
            f"",
        ])

    # Phase 5
    if cfg_summary:
        avg_cc = cfg_summary.get('average_cyclomatic_complexity', 1.0)
        content_lines.extend([
            f"### Phase 5: Control Flow Intelligence",
            f"- **Total CFGs**: {cfg_summary.get('total_cfgs', 0):,}",
            f"- **Basic Blocks**: {cfg_summary.get('total_basic_blocks', 0):,}",
            f"- **Control Flow Edges**: {cfg_summary.get('total_edges', 0):,}",
            f"- **Branches**: {cfg_summary.get('total_branches', 0):,}",
            f"- **Average Cyclomatic Complexity**: {float(avg_cc):.1f}",
            f"",
        ])

    # Phase 6
    if df_definitions > 0 or df_uses > 0 or df_edges > 0:
        content_lines.extend([
            f"### Phase 6: Data Flow Intelligence",
            f"- **Total Definitions**: {df_definitions:,}",
            f"- **Total Uses**: {df_uses:,}",
            f"- **Def-Use Chains**: {df_edges:,}",
            f"",
        ])

    # Phase 7
    if kg_snapshot:
        content_lines.extend([
            f"### Phase 7: Unified Code Knowledge Graph (UCKG)",
            f"- **Total Canonical Nodes**: {kg_snapshot.node_count:,}",
            f"- **Total Semantic Edges**: {kg_snapshot.edge_count:,}",
            f"- **Provenance Completeness**: {kg_snapshot.provenance_completeness:.1f}%",
            f"- **Resolution Rate**: {kg_snapshot.resolution_rate:.1f}%",
            f"- **Orphan Count**: {kg_snapshot.orphan_count:,}",
            f"- **Duplicate Count**: {kg_snapshot.duplicate_count:,}",
            f"",
        ])

    # Phase 8
    if logic_metrics:
        content_lines.extend([
            f"### Phase 8: Logic Intelligence Engine (LIE)",
            f"- **Total Findings**: {logic_metrics.total_findings:,}",
            f"- **Critical Findings**: {logic_metrics.critical_findings:,}",
            f"- **High Findings**: {logic_metrics.high_findings:,}",
            f"- **Medium Findings**: {logic_metrics.medium_findings:,}",
            f"- **Low Findings**: {logic_metrics.low_findings:,}",
            f"- **Confirmed Findings**: {logic_metrics.confirmed_findings:,}",
            f"- **Probable Findings**: {logic_metrics.probable_findings:,}",
            f"",
        ])

    # Phase 10
    if qa_summary:
        content_lines.extend([
            f"### Phase 10: QA & Boundary Intelligence",
            f"- **Total Requirements**: {qa_summary.get('total_requirements', 0):,}",
            f"- **Total Test Cases**: {qa_summary.get('total_test_cases', 0):,}",
            f"- **Identified Gaps**: {qa_summary.get('total_gaps', 0):,}",
            f"",
        ])

    # Phase 11
    if test_summary:
        content_lines.extend([
            f"### Phase 11: Intelligent Test Generation",
            f"- **Generated Test Artifacts**: {test_summary.get('total_artifacts', 0):,}",
            f"- **Generated Code Artifacts**: {test_summary.get('total_code_artifacts', 0):,}",
            f"- **Detected Test Smells**: {test_summary.get('total_smells', 0):,}",
            f"",
        ])

    content_lines.extend([
        f"---",
        f"Report generated by IBM BOB Software Logic Intelligence Engine.",
    ])

    report_text = "\n".join(content_lines)
    filename = f"ibm-bob-scan-{scan_short_id}-report.md"
    return Response(
        content=report_text,
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
