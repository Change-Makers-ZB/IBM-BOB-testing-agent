"""
FastAPI Router for Phase 10 QA Intelligence Engine (QAI).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.qa.ai_qa_generator import AIQAGenerator
from app.analysis.qa.qa_engine import QAIntelligenceEngine
from app.config.database import get_db
from app.repositories.qa_repository import QARepository

router = APIRouter(tags=["Phase 10 — QA Intelligence Engine"])


class AIScenarioGenerateSchema(BaseModel):
    scan_id: str = Field(..., description="ID of active scan")
    target_name: str = Field(..., description="Target symbol, function, or API endpoint")
    requirement_title: str | None = Field(None, description="Optional requirement title")
    test_type: str = Field("UNIT", description="Test type: UNIT, INTEGRATION, API, REGRESSION")


@router.get("/scans/{scan_id}/qa/summary", status_code=status.HTTP_200_OK)
async def get_qa_summary(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get QA summary metrics for scan."""
    repo = QARepository(session)
    summary = await repo.get_summary(scan_id)
    if summary["total_requirements"] == 0 and summary["total_tests"] == 0:
        # Run QA engine lazily if scan has no QA records yet
        engine = QAIntelligenceEngine(session)
        await engine.run_qa_analysis(scan_id)
        await session.commit()
        summary = await repo.get_summary(scan_id)
    return summary


@router.get("/scans/{scan_id}/qa/risks", status_code=status.HTTP_200_OK)
async def get_qa_risks(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get QA risk evaluations."""
    repo = QARepository(session)
    risks = await repo.get_risks(scan_id)
    return [
        {
            "id": r.id,
            "entity_name": r.entity_name,
            "entity_type": r.entity_type,
            "risk_score": r.risk_score,
            "risk_level": r.risk_level.value,
            "explanation": r.explanation,
            "factors": r.factors,
        }
        for r in risks
    ]


@router.get("/scans/{scan_id}/qa/test-gaps", status_code=status.HTTP_200_OK)
async def get_test_gaps(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get identified QA test gaps."""
    repo = QARepository(session)
    gaps = await repo.get_gaps(scan_id)
    return [
        {
            "id": g.id,
            "gap_type": g.gap_type.value,
            "severity": g.severity.value,
            "confidence": g.confidence,
            "title": g.title,
            "description": g.description,
            "code_entities": g.code_entities,
            "evidence": g.evidence,
            "recommended_scenario": g.recommended_scenario,
        }
        for g in gaps
    ]


@router.get("/scans/{scan_id}/qa/requirements", status_code=status.HTTP_200_OK)
async def get_requirements(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get requirements catalog for scan."""
    repo = QARepository(session)
    reqs = await repo.get_requirements(scan_id)
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "source": r.source,
            "source_type": r.source_type.value,
            "requirement_type": r.requirement_type.value,
            "priority": r.priority,
            "category": r.category,
            "acceptance_criteria": r.acceptance_criteria,
            "status": r.status,
        }
        for r in reqs
    ]


@router.get("/scans/{scan_id}/qa/tests", status_code=status.HTTP_200_OK)
async def get_test_cases(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get discovered and generated test cases."""
    repo = QARepository(session)
    tests = await repo.get_tests(scan_id)
    return [
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "objective": t.objective,
            "test_type": t.test_type.value,
            "priority": t.priority.value,
            "risk_level": t.risk_level.value,
            "source": t.source.value,
            "status": t.status.value,
            "file_path": t.file_path,
            "steps": t.steps,
        }
        for t in tests
    ]


@router.get("/scans/{scan_id}/qa/scenarios", status_code=status.HTTP_200_OK)
async def get_test_scenarios(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get generated test scenarios."""
    repo = QARepository(session)
    scenarios = await repo.get_scenarios(scan_id)
    return [
        {
            "id": s.id,
            "title": s.title,
            "description": s.description,
            "objective": s.objective,
            "trigger": s.trigger,
            "inputs": s.inputs,
            "expected_behavior": s.expected_behavior,
            "risk_level": s.risk_level.value,
            "confidence": s.confidence,
            "status": s.status.value,
        }
        for s in scenarios
    ]


@router.get("/scans/{scan_id}/qa/regression", status_code=status.HTTP_200_OK)
async def get_regression_impacts(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    """Get regression impact candidates for scan."""
    repo = QARepository(session)
    impacts = await repo.get_regression_impacts(scan_id)
    return [
        {
            "id": ri.id,
            "changed_entity": ri.changed_entity,
            "affected_entities": ri.affected_entities,
            "affected_tests": ri.affected_tests,
            "affected_requirements": ri.affected_requirements,
            "priority": ri.priority.value,
            "risk_level": ri.risk_level.value,
            "reason": ri.reason,
        }
        for ri in impacts
    ]


@router.post("/qa/scenarios/generate", status_code=status.HTTP_201_CREATED)
async def generate_ai_test_scenario(
    payload: AIScenarioGenerateSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Generate evidence-grounded draft test scenario using Phase 9 ACRE."""
    generator = AIQAGenerator(session)
    scenario = await generator.generate_scenario(
        scan_id=payload.scan_id,
        target_name=payload.target_name,
        requirement_title=payload.requirement_title,
        test_type=payload.test_type,
    )
    repo = QARepository(session)
    saved = await repo.save_scenario(scenario)
    await session.commit()

    return {
        "id": saved.id,
        "scan_id": saved.scan_id,
        "title": saved.title,
        "description": saved.description,
        "objective": saved.objective,
        "trigger": saved.trigger,
        "inputs": saved.inputs,
        "expected_behavior": saved.expected_behavior,
        "boundary_conditions": saved.boundary_conditions,
        "related_requirements": saved.related_requirements,
        "related_code": saved.related_code,
        "risk_level": saved.risk_level.value,
        "confidence": saved.confidence,
        "status": saved.status.value,
    }


@router.post("/qa/analyze", status_code=status.HTTP_200_OK)
async def run_qa_pipeline_analysis(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Trigger on-demand Phase 10 QA Intelligence analysis."""
    engine = QAIntelligenceEngine(session)
    result = await engine.run_qa_analysis(scan_id)
    await session.commit()
    return result
