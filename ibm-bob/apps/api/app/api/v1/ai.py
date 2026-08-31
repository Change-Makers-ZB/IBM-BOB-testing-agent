"""
FastAPI Router for Phase 9 AI Code Reasoning Engine (ACRE).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ai.engine import AICodeReasoningEngine
from app.config.database import get_db
from app.repositories.ai_repository import AIRepository

router = APIRouter(prefix="/ai", tags=["Phase 9 — AI Code Reasoning Engine"])


class AIReasoningRequestSchema(BaseModel):
    scan_id: str = Field(..., description="ID of the scan to query")
    query: str = Field(..., description="User reasoning question or prompt")
    scope: str = Field("repository", description="Scope: repository, file, function, class, symbol, project")
    mode: str | None = Field(None, description="Mode: EXPLAIN, TRACE, IMPACT, LOGIC, ARCHITECTURE, INVESTIGATE")
    session_id: str | None = Field(None, description="Optional reasoning session ID")
    max_depth: int = Field(5, description="Max depth for graph traversal")
    constraints: dict[str, Any] = Field(default_factory=dict)


@router.post("/reason", status_code=status.HTTP_200_OK)
async def reason_query(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Execute evidence-grounded AI code reasoning query."""
    engine = AICodeReasoningEngine(session)
    result = await engine.reason(
        scan_id=payload.scan_id,
        query=payload.query,
        scope=payload.scope,
        mode=payload.mode,
        session_id=payload.session_id,
        max_depth=payload.max_depth,
        constraints=payload.constraints,
    )
    repo = AIRepository(session)
    await repo.save_reasoning_result(result)
    await session.commit()
    return result


@router.post("/explain", status_code=status.HTTP_200_OK)
async def explain_code(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Explain code behavior, functions, or modules."""
    payload.mode = "EXPLAIN"
    return await reason_query(payload, session)


@router.post("/trace", status_code=status.HTTP_200_OK)
async def trace_flow(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Trace data-flow or call execution paths."""
    payload.mode = "TRACE"
    return await reason_query(payload, session)


@router.post("/impact", status_code=status.HTTP_200_OK)
async def analyze_impact(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Analyze architectural impact of modifying a symbol or class."""
    payload.mode = "IMPACT"
    return await reason_query(payload, session)


@router.post("/investigate", status_code=status.HTTP_200_OK)
async def investigate_finding(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Investigate a specific Phase 8 logic finding."""
    payload.mode = "INVESTIGATE"
    return await reason_query(payload, session)


@router.post("/architecture", status_code=status.HTTP_200_OK)
async def analyze_architecture(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Summarize repository component architecture and UCKG topology."""
    payload.mode = "ARCHITECTURE"
    return await reason_query(payload, session)


@router.post("/compare", status_code=status.HTTP_200_OK)
async def compare_scans(
    payload: AIReasoningRequestSchema,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Compare reasoning diff between scans."""
    payload.mode = "COMPARE"
    return await reason_query(payload, session)


@router.get("/responses/{response_id}", status_code=status.HTTP_200_OK)
async def get_response_by_id(
    response_id: str,
    session: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Fetch stored AI reasoning response by ID."""
    repo = AIRepository(session)
    resp = await repo.get_response(response_id)
    if not resp:
        raise HTTPException(status_code=404, detail=f"Response {response_id} not found.")
    return {
        "id": resp.id,
        "request_id": resp.request_id,
        "scan_id": resp.scan_id,
        "session_id": resp.session_id,
        "answer": resp.answer,
        "certainty": resp.certainty,
        "confidence": resp.confidence,
        "model": resp.model,
        "prompt_version": resp.prompt_version,
        "created_at": resp.created_at.isoformat() if resp.created_at else None,
    }
