"""
Async Database Repository for Phase 9 AI Code Reasoning Engine (ACRE).
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_reasoning import (
    AIModelUsage,
    AIReasoningCache,
    ReasoningAudit,
    ReasoningClaim,
    ReasoningEvidence,
    ReasoningRequest,
    ReasoningResponse,
    ReasoningSession,
    ReasoningTrace,
)


class AIRepository:
    """Handles async persistence & retrieval of Phase 9 AI records."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_or_create_session(self, scan_id: str, project_id: str | None = None) -> ReasoningSession:
        stmt = select(ReasoningSession).where(ReasoningSession.scan_id == scan_id)
        res = await self.session.scalars(stmt)
        existing = res.first()
        if existing:
            return existing

        session_obj = ReasoningSession(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            project_id=project_id,
        )
        self.session.add(session_obj)
        await self.session.flush()
        return session_obj

    async def get_response(self, response_id: str) -> ReasoningResponse | None:
        stmt = select(ReasoningResponse).where(ReasoningResponse.id == response_id)
        res = await self.session.scalars(stmt)
        return res.first()

    async def save_reasoning_result(self, result_dict: dict[str, Any]) -> ReasoningResponse:
        scan_id = result_dict["scan_id"]
        session_id = result_dict.get("session_id")

        if not session_id:
            session_obj = await self.get_or_create_session(scan_id)
            session_id = session_obj.id

        req = ReasoningRequest(
            id=str(uuid.uuid4()),
            session_id=session_id,
            scan_id=scan_id,
            query=result_dict["query"],
            scope=result_dict.get("scope", "repository"),
            mode=result_dict.get("mode", "EXPLAIN"),
        )
        self.session.add(req)
        await self.session.flush()

        resp = ReasoningResponse(
            id=result_dict.get("response_id") or str(uuid.uuid4()),
            request_id=req.id,
            scan_id=scan_id,
            session_id=session_id,
            answer=result_dict["answer"],
            certainty=result_dict.get("certainty", "SUPPORTED"),
            confidence=result_dict.get("confidence", 0.85),
            model=result_dict.get("model", "mock-deterministic-v1"),
            prompt_version=result_dict.get("prompt_version", "p9-v1.0"),
        )
        self.session.add(resp)
        await self.session.flush()

        # Save claims
        for cl in result_dict.get("claims", []):
            rc = ReasoningClaim(
                id=str(uuid.uuid4()),
                response_id=resp.id,
                statement=cl.get("statement", ""),
                claim_type=cl.get("claim_type", "FACT"),
                certainty=cl.get("certainty", "SUPPORTED"),
                validation_status=cl.get("validation_status", "VALID"),
                evidence_ids=cl.get("evidence_ids", []),
            )
            self.session.add(rc)

        # Save trace if present
        tr = result_dict.get("trace")
        if tr:
            rtrace = ReasoningTrace(
                id=str(uuid.uuid4()),
                response_id=resp.id,
                source=tr.get("source", "Source"),
                sink=tr.get("sink", "Sink"),
                intermediate_nodes=tr.get("intermediate_nodes", []),
                intermediate_edges=tr.get("intermediate_edges", []),
                conditions=tr.get("conditions", []),
                confidence=tr.get("confidence", 0.9),
            )
            self.session.add(rtrace)

        # Save audit
        aud = result_dict.get("audit", {})
        raud = ReasoningAudit(
            id=str(uuid.uuid4()),
            request_id=req.id,
            response_id=resp.id,
            model=resp.model,
            prompt_version=resp.prompt_version,
            latency_ms=aud.get("latency_ms", 0.0),
            input_tokens=aud.get("input_tokens", 0),
            output_tokens=aud.get("output_tokens", 0),
            total_cost=aud.get("cost_usd", 0.0),
            claims_count=len(result_dict.get("claims", [])),
            validated_claims_count=aud.get("valid_claims", 0),
            rejected_claims_count=aud.get("rejected_claims", 0),
        )
        self.session.add(raud)
        await self.session.flush()

        return resp
