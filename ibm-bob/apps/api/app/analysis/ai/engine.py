"""
Master AI Code Reasoning Engine (ACRE) Orchestrator for Phase 9.

Coordinates Query Understanding -> Entity Resolution -> Evidence Retrieval (Graph-RAG)
-> LLM Generation -> Claim Validation -> Evidence Citation Binding -> Audit Logging.
"""

from __future__ import annotations

import time
import uuid
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ai.claim_validator import ClaimValidator
from app.analysis.ai.entity_resolver import EntityResolver
from app.analysis.ai.evidence_bundle import EvidenceBundle
from app.analysis.ai.providers.base_provider import LLMProvider
from app.analysis.ai.providers.mock_provider import MockDeterministicProvider
from app.analysis.ai.query_understanding import QueryUnderstandingEngine
from app.analysis.ai.retriever import ReasoningRetriever
from app.models.ai_reasoning import (
    CertaintyLevel,
    ReasoningAudit,
    ReasoningClaim,
    ReasoningEvidence,
    ReasoningRequest,
    ReasoningResponse,
    ReasoningSession,
    ReasoningTrace,
)

log = structlog.get_logger(__name__)


class AICodeReasoningEngine:
    """Master orchestrator for Phase 9 AI reasoning queries."""

    def __init__(self, session: AsyncSession, provider: LLMProvider | None = None) -> None:
        self.session = session
        self.provider = provider or MockDeterministicProvider()
        self.query_engine = QueryUnderstandingEngine()
        self.entity_resolver = EntityResolver(session)
        self.retriever = ReasoningRetriever(session)
        self.claim_validator = ClaimValidator()

    async def reason(
        self,
        *,
        scan_id: str,
        query: str,
        scope: str = "repository",
        mode: str | None = None,
        session_id: str | None = None,
        max_depth: int = 5,
        constraints: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        t_start = time.perf_counter()

        # 1. Query Understanding
        qu = self.query_engine.analyze(query, default_scope=scope)
        target_mode = mode or qu.mode

        # 2. Entity Resolution
        resolved_entities = await self.entity_resolver.resolve_entities(scan_id, qu.target_entities)

        # Check for ambiguous entity match
        ambiguous_item = next((r for r in resolved_entities if r.is_ambiguous), None)

        # 3. Evidence Retrieval (Graph-RAG)
        evidence_bundle = await self.retriever.retrieve_evidence(
            scan_id=scan_id,
            query=query,
            resolved_entities=resolved_entities,
            max_depth=max_depth,
        )

        # Handle ambiguous entity response gracefully
        if ambiguous_item:
            cand_names = [c.get("name", "symbol") for c in ambiguous_item.candidates[:3]]
            answer_text = (
                f"### Ambiguous Entity Reference: `{ambiguous_item.query_str}`\n\n"
                f"Multiple matching entities exist in this scan:\n"
                + "\n".join([f"- `{c['name']}` ({c.get('kind', 'symbol')}) in `{c.get('file_path', 'source')}`" for c in ambiguous_item.candidates])
                + "\n\nPlease specify which candidate you would like to analyze."
            )
            return {
                "response_id": str(uuid.uuid4()),
                "scan_id": scan_id,
                "session_id": session_id,
                "query": query,
                "answer": answer_text,
                "certainty": CertaintyLevel.POSSIBLE.value,
                "confidence": 0.5,
                "claims": [],
                "evidence": [],
                "citations": [],
                "ambiguities": [f"Multiple entities match '{ambiguous_item.query_str}': {', '.join(cand_names)}"],
                "limitations": ["Ambiguous entity reference requires user clarification."],
                "model": "mock-deterministic-v1",
                "prompt_version": "p9-v1.0",
                "trace": None,
            }

        # 4. LLM Provider Generation
        llm_result = await self.provider.generate(
            query=query,
            mode=target_mode,
            evidence_bundle=evidence_bundle,
            constraints=constraints,
        )

        # 5. Claim Validation & Hallucination Guard
        validated_claims, valid_cnt, rejected_cnt = self.claim_validator.validate_claims(
            raw_claims=llm_result.raw_claims,
            answer_text=llm_result.answer,
            evidence_bundle=evidence_bundle,
        )

        t_end = time.perf_counter()
        latency_ms = (t_end - t_start) * 1000.0

        # Construct Output Citations
        citations = []
        for snip in evidence_bundle.source_snippets:
            citations.append({
                "type": "FILE",
                "file_path": snip.get("file_path"),
                "start_line": snip.get("start_line"),
                "end_line": snip.get("end_line"),
            })
        for sym in evidence_bundle.symbols:
            citations.append({
                "type": "SYMBOL",
                "symbol_id": sym.get("id"),
                "name": sym.get("name"),
                "file_path": sym.get("file_path"),
            })
        for lf in evidence_bundle.logic_findings:
            citations.append({
                "type": "LOGIC_FINDING",
                "finding_id": lf.get("id"),
                "rule_id": lf.get("rule_id"),
                "title": lf.get("title"),
            })

        # Construct Reasoning Trace if mode is TRACE
        trace_data = None
        if target_mode == "TRACE" or evidence_bundle.data_paths:
            src = evidence_bundle.data_paths[0].get("source", "Input") if evidence_bundle.data_paths else "Entry"
            snk = evidence_bundle.data_paths[0].get("sink", "Target") if evidence_bundle.data_paths else "Exit"
            trace_data = {
                "source": src,
                "sink": snk,
                "intermediate_nodes": evidence_bundle.graph_nodes[:5],
                "intermediate_edges": evidence_bundle.graph_edges[:5],
                "conditions": ["Valid Execution Path"],
                "confidence": 0.95,
            }

        response_id = str(uuid.uuid4())

        return {
            "response_id": response_id,
            "scan_id": scan_id,
            "session_id": session_id,
            "query": query,
            "mode": target_mode,
            "answer": llm_result.answer,
            "certainty": llm_result.certainty,
            "confidence": llm_result.confidence,
            "claims": [
                {
                    "statement": vc.statement,
                    "claim_type": vc.claim_type,
                    "certainty": vc.certainty,
                    "validation_status": vc.validation_status,
                    "evidence_ids": vc.evidence_ids,
                    "reason": vc.reason,
                }
                for vc in validated_claims
            ],
            "evidence": {
                "provenance_fingerprint": evidence_bundle.provenance_fingerprint,
                "symbols_count": len(evidence_bundle.symbols),
                "nodes_count": len(evidence_bundle.graph_nodes),
                "edges_count": len(evidence_bundle.graph_edges),
                "findings_count": len(evidence_bundle.logic_findings),
                "snippets_count": len(evidence_bundle.source_snippets),
            },
            "citations": citations,
            "trace": trace_data,
            "audit": {
                "latency_ms": latency_ms,
                "input_tokens": llm_result.input_tokens,
                "output_tokens": llm_result.output_tokens,
                "cost_usd": llm_result.cost_usd,
                "valid_claims": valid_cnt,
                "rejected_claims": rejected_cnt,
            },
            "limitations": llm_result.limitations,
            "model": llm_result.model,
            "prompt_version": "p9-v1.0",
        }
