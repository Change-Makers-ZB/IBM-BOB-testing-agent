"""
FastAPI Router for Phase 11: Intelligent Test Engine (ITE).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.test_engine.test_engine import MasterTestEngine
from app.config.database import get_db
from app.repositories.test_engine_repository import TestEngineRepository

router = APIRouter(tags=["Phase 11 — Intelligent Test Engine"])


class TestGenerateSchema(BaseModel):
    scan_id: str = Field(..., description="ID of active scan")
    target_name: str = Field(..., description="Target symbol, function, API, or component")
    test_type: str = Field("UNIT_TEST", description="Test type: UNIT_TEST, INTEGRATION_TEST, API_TEST, NEGATIVE_TEST, BOUNDARY_TEST, REGRESSION_TEST")
    framework: str = Field("pytest", description="Testing framework: pytest, jest, junit, go test")
    language: str = Field("python", description="Target programming language")


class TestReviewSchema(BaseModel):
    action: str = Field(..., description="Review action: APPROVE, REJECT")
    comments: str | None = Field(None, description="Optional reviewer comments")


@router.get("/scans/{scan_id}/tests/summary", status_code=status.HTTP_200_OK)
async def get_test_engine_summary(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get Phase 11 test generation summary metrics."""
    repo = TestEngineRepository(session)
    summary = await repo.get_summary(scan_id)
    if summary["total_artifacts"] == 0:
        # Run test engine lazily for default symbol
        engine = MasterTestEngine(session)
        await engine.generate_test_pipeline(
            scan_id=scan_id,
            target_name="ASTParseStage",
            test_type="UNIT_TEST",
        )
        await session.commit()
        summary = await repo.get_summary(scan_id)
    return summary


@router.get("/scans/{scan_id}/tests/generated", status_code=status.HTTP_200_OK)
async def get_generated_test_artifacts(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get all generated Phase 11 test artifacts."""
    repo = TestEngineRepository(session)
    artifacts = await repo.get_artifacts(scan_id)
    return [
        {
            "id": a.id,
            "type": a.type.value,
            "language": a.language,
            "framework": a.framework,
            "file_path": a.file_path,
            "target_symbol": a.target_symbol,
            "status": a.status.value,
            "generation_method": a.generation_method.value,
            "confidence": a.confidence,
            "risk": a.risk,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in artifacts
    ]


@router.get("/tests/generated/{artifact_id}", status_code=status.HTTP_200_OK)
async def get_generated_artifact_detail(
    artifact_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get detailed test artifact content and code validation."""
    repo = TestEngineRepository(session)
    art = await repo.get_artifact_by_id(artifact_id)
    if not art:
        raise HTTPException(status_code=404, detail=f"Test artifact '{artifact_id}' not found")

    code_art = await repo.get_code_artifact(artifact_id)

    return {
        "id": art.id,
        "scan_id": art.scan_id,
        "type": art.type.value,
        "language": art.language,
        "framework": art.framework,
        "file_path": art.file_path,
        "target_symbol": art.target_symbol,
        "content": art.content,
        "status": art.status.value,
        "generation_method": art.generation_method.value,
        "confidence": art.confidence,
        "risk": art.risk,
        "validation": {
            "syntax_valid": code_art.syntax_valid if code_art else True,
            "symbols_resolved": code_art.symbols_resolved if code_art else True,
            "framework_valid": code_art.framework_valid if code_art else True,
            "security_clean": code_art.security_clean if code_art else True,
            "issues": code_art.validation_issues if code_art else [],
        },
    }


@router.get("/scans/{scan_id}/tests/smells", status_code=status.HTTP_200_OK)
async def get_test_smells(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get identified test quality smells."""
    repo = TestEngineRepository(session)
    smells = await repo.get_smells(scan_id)
    return [
        {
            "id": sm.id,
            "artifact_id": sm.artifact_id,
            "smell_type": sm.smell_type,
            "severity": sm.severity.value,
            "description": sm.description,
            "recommendation": sm.recommendation,
        }
        for sm in smells
    ]


@router.post("/tests/generate/{mode}", status_code=status.HTTP_201_CREATED)
async def generate_test_by_mode(
    mode: str,
    payload: TestGenerateSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Generate test artifact by mode (unit, integration, api, negative, boundary, regression, state, property)."""
    engine = MasterTestEngine(session)
    test_type_str = f"{mode.upper()}_TEST" if not mode.endswith("_TEST") else mode.upper()

    res = await engine.generate_test_pipeline(
        scan_id=payload.scan_id,
        target_name=payload.target_name,
        test_type=test_type_str,
        framework=payload.framework,
        language=payload.language,
    )
    await session.commit()
    return res


@router.post("/tests/generated/{artifact_id}/review", status_code=status.HTTP_200_OK)
async def review_test_artifact(
    artifact_id: str,
    payload: TestReviewSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Submit human review (APPROVE / REJECT) for generated test artifact."""
    repo = TestEngineRepository(session)
    art = await repo.review_artifact(artifact_id, payload.action, payload.comments)
    if not art:
        raise HTTPException(status_code=404, detail=f"Test artifact '{artifact_id}' not found")
    await session.commit()

    return {
        "artifact_id": art.id,
        "status": art.status.value,
        "action": payload.action.upper(),
        "message": f"Test artifact '{art.id}' reviewed cleanly as {art.status.value}",
    }
