"""
FastAPI Router for Phase 14: Intelligent Code Repair & Autonomous Fix Validation Engine (ICRE).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.repair_engine.ai_repair_assistant import AIRepairAssistant
from app.analysis.repair_engine.master_repair_engine import MasterRepairEngine
from app.config.database import get_db
from app.models.repair_engine import RepairReview, RepairStatus
from app.repositories.repair_repository import RepairRepository

router = APIRouter(tags=["Phase 14 — Intelligent Code Repair Engine"])


class RepairAnalyzeRequest(BaseModel):
    scan_id: str = Field(..., description="ID of active scan")
    defect_id: str | None = Field(None, description="Diagnosed defect ID")


class RepairReviewRequest(BaseModel):
    action: str = Field(..., description="Review action: APPROVE, REJECT, REQUEST_CHANGES")
    comments: str | None = Field(None, description="Review feedback notes")


class AssistantRepairQueryRequest(BaseModel):
    scan_id: str = Field(..., description="Active scan ID")
    repair_id: str = Field(..., description="Repair ID")
    query: str = Field("How can this defect be fixed?", description="Developer repair query")


@router.get("/scans/{scan_id}/repairs/summary", status_code=status.HTTP_200_OK)
async def get_repair_summary(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get Phase 14 ICRE repair summary telemetry."""
    repo = RepairRepository(session)
    summary = await repo.get_summary(scan_id)
    if summary["total_repairs"] == 0:
        # Run master repair engine lazily
        engine = MasterRepairEngine(session)
        await engine.analyze_and_generate_repair(scan_id=scan_id)
        summary = await repo.get_summary(scan_id)
    return summary


@router.post("/repairs/generate", status_code=status.HTTP_201_CREATED)
async def generate_code_repair(
    payload: RepairAnalyzeRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Trigger Phase 14 automated repair pipeline."""
    engine = MasterRepairEngine(session)
    res = await engine.analyze_and_generate_repair(
        scan_id=payload.scan_id,
        defect_id=payload.defect_id,
    )
    return res


@router.get("/scans/{scan_id}/repairs", status_code=status.HTTP_200_OK)
async def list_repairs(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """List repair artifacts for a scan."""
    repo = RepairRepository(session)
    repairs = await repo.get_repairs(scan_id)
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status.value,
            "repair_type": r.repair_type.value,
            "confidence": r.confidence.value,
            "risk_level": r.risk_level.value,
            "risk_score": r.risk_score,
            "files_changed": r.files_changed,
            "lines_added": r.lines_added,
            "lines_removed": r.lines_removed,
            "created_at": r.created_at.isoformat(),
        }
        for r in repairs
    ]


@router.get("/repairs/{repair_id}", status_code=status.HTTP_200_OK)
async def get_repair_detail(
    repair_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get detailed repair artifact with candidates and hypotheses."""
    repo = RepairRepository(session)
    repair = await repo.get_repair_by_id(repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail=f"Repair '{repair_id}' not found")

    candidates = await repo.get_candidates(repair_id)
    hypothesis = await repo.get_hypothesis(repair_id)

    return {
        "id": repair.id,
        "scan_id": repair.scan_id,
        "defect_id": repair.defect_id,
        "title": repair.title,
        "description": repair.description,
        "status": repair.status.value,
        "repair_type": repair.repair_type.value,
        "confidence": repair.confidence.value,
        "risk_level": repair.risk_level.value,
        "risk_score": repair.risk_score,
        "hypothesis": {
            "description": hypothesis.description,
            "affected_code": hypothesis.affected_code,
            "expected_behavior": hypothesis.expected_behavior,
            "proposed_change": hypothesis.proposed_change,
        } if hypothesis else None,
        "candidates": [
            {
                "id": c.id,
                "strategy": c.strategy.value,
                "confidence": c.confidence,
                "risk_score": c.risk_score,
                "validation_status": c.validation_status,
                "test_status": c.test_status,
                "ranking_score": c.ranking_score,
                "patch_diff": c.patch_diff,
                "explanation": c.explanation,
            }
            for c in candidates
        ],
    }


@router.post("/repairs/{repair_id}/review", status_code=status.HTTP_200_OK)
async def review_repair_candidate(
    repair_id: str,
    payload: RepairReviewRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Human review & approval action (APPROVE, REJECT)."""
    repo = RepairRepository(session)
    repair = await repo.get_repair_by_id(repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail=f"Repair '{repair_id}' not found")

    action_upper = payload.action.upper()
    if action_upper == "APPROVE":
        repair.status = RepairStatus.APPROVED
    elif action_upper == "REJECT":
        repair.status = RepairStatus.REJECTED

    rev = RepairReview(
        repair_id=repair_id,
        action=action_upper,
        comments=payload.comments,
    )
    await repo.add_review(rev)
    await session.commit()

    return {
        "repair_id": repair_id,
        "new_status": repair.status.value,
        "action": action_upper,
        "comments": payload.comments,
    }


@router.post("/repairs/assistant", status_code=status.HTTP_200_OK)
async def run_ai_repair_assistant(
    payload: AssistantRepairQueryRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Interactive AI Repair Assistant with claim validation."""
    repo = RepairRepository(session)
    repair = await repo.get_repair_by_id(payload.repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail=f"Repair '{payload.repair_id}' not found")

    assistant = AIRepairAssistant(session)
    res = await assistant.answer_repair_query(
        scan_id=payload.scan_id,
        repair_id=payload.repair_id,
        query=payload.query,
        repair_title=repair.title,
        affected_code="app/main.py -> ASTParseStage",
        explanation=repair.description,
    )
    return res
