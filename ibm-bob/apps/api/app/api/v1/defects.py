"""
FastAPI Router for Phase 13: Defect Intelligence & Autonomous Failure Diagnosis Engine (DIE).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.defect_engine.ai_debugging_assistant import AIDebuggingAssistant
from app.analysis.defect_engine.master_defect_engine import MasterDefectEngine
from app.config.database import get_db
from app.models.defect_engine import DefectReview, DefectStatus
from app.repositories.defect_repository import DefectRepository

router = APIRouter(tags=["Phase 13 — Defect Intelligence Engine"])


class DefectAnalyzeRequest(BaseModel):
    scan_id: str = Field(..., description="ID of active scan")
    execution_id: str | None = Field(None, description="STERE runtime execution ID")
    test_name: str = Field("test_astparsesstage", description="Name of failing test")
    failure_message: str | None = Field("AssertionError: Expected ASTNode count > 0", description="Error snippet")
    stack_trace: str | None = Field(None, description="Raw stack trace")


class DefectReviewRequest(BaseModel):
    action: str = Field(..., description="Triage action: CONFIRM, REJECT, DUPLICATE, RECLASSIFY")
    comments: str | None = Field(None, description="Review notes")


class AssistantQueryRequest(BaseModel):
    scan_id: str = Field(..., description="Active scan ID")
    defect_id: str = Field(..., description="Defect ID")
    query: str = Field("Why did this test fail?", description="Developer question")


@router.get("/scans/{scan_id}/defects/summary", status_code=status.HTTP_200_OK)
async def get_defect_summary(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get Phase 13 DIE defect summary metrics."""
    repo = DefectRepository(session)
    summary = await repo.get_summary(scan_id)
    if summary["total_defects"] == 0:
        # Run default analysis pipeline lazily
        engine = MasterDefectEngine(session)
        await engine.analyze_and_triage_failure(
            scan_id=scan_id,
            test_name="test_astparsesstage",
            failure_message="AssertionError: Expected ASTNode count > 0 in ASTParseStage",
        )
        summary = await repo.get_summary(scan_id)
    return summary


@router.post("/defects/analyze", status_code=status.HTTP_201_CREATED)
async def analyze_failure_and_create_defect(
    payload: DefectAnalyzeRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Trigger Phase 13 defect analysis pipeline."""
    engine = MasterDefectEngine(session)
    res = await engine.analyze_and_triage_failure(
        scan_id=payload.scan_id,
        execution_id=payload.execution_id,
        test_name=payload.test_name,
        failure_message=payload.failure_message,
        stack_trace=payload.stack_trace,
    )
    return res


@router.get("/scans/{scan_id}/defects", status_code=status.HTTP_200_OK)
async def list_defects(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """List detected defects for a scan."""
    repo = DefectRepository(session)
    defects = await repo.get_defects(scan_id)
    return [
        {
            "id": d.id,
            "title": d.title,
            "classification": d.classification.value,
            "severity": d.severity.value,
            "priority": d.priority.value,
            "status": d.status.value,
            "confidence": d.confidence.value,
            "root_cause": d.root_cause,
            "affected_symbol": d.affected_symbol,
            "affected_file": d.affected_file,
            "created_at": d.created_at.isoformat(),
        }
        for d in defects
    ]


@router.get("/defects/{defect_id}", status_code=status.HTTP_200_OK)
async def get_defect_detail(
    defect_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get detailed defect record with root cause & fix suggestions."""
    repo = DefectRepository(session)
    defect = await repo.get_defect_by_id(defect_id)
    if not defect:
        raise HTTPException(status_code=404, detail=f"Defect '{defect_id}' not found")

    rca = await repo.get_root_cause(defect_id)
    repro = await repo.get_reproduction_plan(defect_id)
    fix = await repo.get_fix_suggestion(defect_id)

    return {
        "id": defect.id,
        "scan_id": defect.scan_id,
        "title": defect.title,
        "description": defect.description,
        "classification": defect.classification.value,
        "severity": defect.severity.value,
        "priority": defect.priority.value,
        "status": defect.status.value,
        "confidence": defect.confidence.value,
        "root_cause_analysis": {
            "primary_hypothesis": rca.primary_hypothesis,
            "alternative_hypotheses": rca.alternative_hypotheses,
            "affected_path": rca.affected_path,
            "recommended_investigation": rca.recommended_investigation,
        } if rca else None,
        "reproduction_plan": {
            "test_command": repro.test_command,
            "steps": repro.steps,
        } if repro else None,
        "fix_suggestion": {
            "summary": fix.suggestion_summary,
            "code_snippet": fix.affected_code_snippet,
            "proposed_patch": fix.proposed_patch_concept,
        } if fix else None,
    }


@router.post("/defects/{defect_id}/review", status_code=status.HTTP_200_OK)
async def review_defect(
    defect_id: str,
    payload: DefectReviewRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Human review & triage action (CONFIRM, REJECT, DUPLICATE)."""
    repo = DefectRepository(session)
    defect = await repo.get_defect_by_id(defect_id)
    if not defect:
        raise HTTPException(status_code=404, detail=f"Defect '{defect_id}' not found")

    action_upper = payload.action.upper()
    if action_upper == "CONFIRM":
        defect.status = DefectStatus.CONFIRMED
    elif action_upper == "REJECT":
        defect.status = DefectStatus.REJECTED
    elif action_upper == "DUPLICATE":
        defect.status = DefectStatus.DUPLICATE

    rev = DefectReview(
        defect_id=defect_id,
        action=action_upper,
        comments=payload.comments,
    )
    await repo.add_review(rev)
    await session.commit()

    return {
        "defect_id": defect_id,
        "new_status": defect.status.value,
        "action": action_upper,
        "comments": payload.comments,
    }


@router.post("/defects/assistant", status_code=status.HTTP_200_OK)
async def run_ai_debugging_assistant(
    payload: AssistantQueryRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Interactive AI Debugging Assistant with claim validation."""
    repo = DefectRepository(session)
    defect = await repo.get_defect_by_id(payload.defect_id)
    if not defect:
        raise HTTPException(status_code=404, detail=f"Defect '{payload.defect_id}' not found")

    assistant = AIDebuggingAssistant(session)
    res = await assistant.answer_developer_query(
        scan_id=payload.scan_id,
        defect_id=payload.defect_id,
        query=payload.query,
        defect_title=defect.title,
        affected_symbol=defect.affected_symbol or "ASTParseStage",
        affected_file=defect.affected_file or "app/main.py",
        root_cause=defect.root_cause or "Condition contract mismatch",
    )
    return res
