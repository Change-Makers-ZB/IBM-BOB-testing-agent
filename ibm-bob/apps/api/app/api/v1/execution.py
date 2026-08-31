"""
FastAPI Router for Phase 12: Secure Test Execution & Runtime Validation Engine (STERE).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.execution_engine.ai_failure_analyst import AIFailureAnalyst
from app.analysis.execution_engine.master_execution_engine import MasterExecutionEngine
from app.config.database import get_db
from app.repositories.execution_repository import ExecutionRepository

router = APIRouter(tags=["Phase 12 — Secure Test Execution Engine"])


class ExecutionRunRequest(BaseModel):
    scan_id: str = Field(..., description="ID of active scan")
    target_path: str = Field("tests/unit/test_astparsesstage.py", description="Target test file or symbol path")
    execution_mode: str = Field("SINGLE_TEST", description="Execution mode: SINGLE_TEST, TEST_SUITE, REGRESSION")
    framework: str = Field("pytest", description="Testing framework: pytest, jest, junit, go test")
    coverage_enabled: bool = Field(True, description="Enable runtime coverage collection")


@router.get("/scans/{scan_id}/execution/summary", status_code=status.HTTP_200_OK)
async def get_execution_summary(
    scan_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get Phase 12 STERE execution summary metrics."""
    repo = ExecutionRepository(session)
    summary = await repo.get_summary(scan_id)
    if summary["total_runs"] == 0:
        # Run default execution pipeline lazily
        engine = MasterExecutionEngine(session)
        await engine.execute_test_pipeline(
            scan_id=scan_id,
            target_path="tests/unit/test_astparsesstage.py",
            execution_mode="SINGLE_TEST",
        )
        summary = await repo.get_summary(scan_id)
    return summary


@router.post("/execution/run", status_code=status.HTTP_201_CREATED)
async def run_test_execution(
    payload: ExecutionRunRequest,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Trigger secure test execution inside process sandbox."""
    engine = MasterExecutionEngine(session)
    res = await engine.execute_test_pipeline(
        scan_id=payload.scan_id,
        target_path=payload.target_path,
        execution_mode=payload.execution_mode,
        framework=payload.framework,
        coverage_enabled=payload.coverage_enabled,
    )
    return res


@router.get("/execution/{execution_id}", status_code=status.HTTP_200_OK)
async def get_execution_detail(
    execution_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Get detailed job status and test execution results."""
    repo = ExecutionRepository(session)
    job = await repo.get_job_by_id(execution_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Execution job '{execution_id}' not found")

    results = await repo.get_results(execution_id)
    failure = await repo.get_failure_analysis(execution_id)

    return {
        "execution_id": job.id,
        "scan_id": job.scan_id,
        "status": job.status.value,
        "execution_mode": job.execution_mode.value,
        "exit_code": job.exit_code,
        "duration_ms": job.duration_ms,
        "results_count": len(results),
        "results": [
            {
                "id": r.id,
                "test_name": r.test_name,
                "status": r.status.value,
                "duration_ms": r.duration_ms,
                "failure_message": r.failure_message,
                "stack_trace": r.stack_trace,
            }
            for r in results
        ],
        "failure_analysis": {
            "classification": failure.classification.value,
            "root_cause_summary": failure.root_cause_summary,
            "recommendation": failure.recommendation,
        } if failure else None,
    }


@router.post("/execution/{execution_id}/analyze-failure", status_code=status.HTTP_200_OK)
async def analyze_execution_failure(
    execution_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Trigger Phase 9 AI Failure Analyst with claim validation."""
    repo = ExecutionRepository(session)
    job = await repo.get_job_by_id(execution_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Execution job '{execution_id}' not found")

    results = await repo.get_results(execution_id)
    res_first = results[0] if results else None

    ai_analyst = AIFailureAnalyst(session)
    res = await ai_analyst.analyze_failure_with_ai(
        scan_id=job.scan_id,
        execution_id=job.id,
        test_name=res_first.test_name if res_first else "TestExecutionJob",
        status=res_first.status if res_first else job.status,
        stdout=res_first.stdout if res_first else None,
        stderr=res_first.stderr if res_first else None,
        stack_trace=res_first.stack_trace if res_first else None,
    )
    return res
