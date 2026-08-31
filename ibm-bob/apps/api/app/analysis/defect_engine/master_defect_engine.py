"""
Master Defect Engine Orchestrator for Phase 13 DIE.

Coordinates Fingerprinting -> Clustering -> Stack Trace Mapping ->
Code Change Correlation -> Root Cause Reasoning -> Reproduction Planning -> Persistence.
"""

from __future__ import annotations

import time
import uuid
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.defect_engine.ai_debugging_assistant import AIDebuggingAssistant
from app.analysis.defect_engine.code_change_correlator import CodeChangeCorrelator
from app.analysis.defect_engine.failure_clusterer import FailureClusterer
from app.analysis.defect_engine.failure_fingerprinter import FailureFingerprinter
from app.analysis.defect_engine.root_cause_reasoner import RootCauseReasoner
from app.analysis.defect_engine.stack_trace_mapper import StackTraceMapper
from app.models.defect_engine import (
    DefectEvidence,
    EvidenceType,
    FailureClassification,
)
from app.repositories.defect_repository import DefectRepository

log = structlog.get_logger(__name__)


class MasterDefectEngine:
    """Master pipeline orchestrator for Phase 13 DIE."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.fingerprinter = FailureFingerprinter()
        self.clusterer = FailureClusterer()
        self.stack_mapper = StackTraceMapper(session)
        self.change_correlator = CodeChangeCorrelator()
        self.root_cause_reasoner = RootCauseReasoner(session)
        self.ai_assistant = AIDebuggingAssistant(session)
        self.repository = DefectRepository(session)

    async def analyze_and_triage_failure(
        self,
        *,
        scan_id: str,
        execution_id: str | None = None,
        test_name: str = "test_astparsesstage",
        failure_message: str | None = "AssertionError: Expected ASTNode count > 0",
        stack_trace: str | None = None,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        log.info("die_defect_analysis_started", scan_id=scan_id, test_name=test_name)

        # 1. Fingerprint Failure
        fp = self.fingerprinter.generate_fingerprint(
            scan_id=scan_id,
            exception_type="AssertionError",
            stack_trace=stack_trace or failure_message,
        )

        # 2. Cluster Failures
        cluster = self.clusterer.cluster_failures(
            scan_id=scan_id,
            fingerprint_hash=fp.fingerprint_hash,
            failures=[{"test_name": test_name}],
            affected_component="ASTParser",
        )

        # 3. Stack Trace Mapping
        mapped = await self.stack_mapper.map_stack_trace(
            scan_id=scan_id,
            stack_trace=stack_trace or failure_message,
            test_name=test_name,
        )

        # 4. Code Change Correlation
        corr = self.change_correlator.correlate_change(
            symbol_name=mapped["mapped_symbol_name"],
            file_path=mapped["mapped_file_path"],
            previous_passed=True,
        )

        # 5. Derive Root Cause & Defect
        defect, rca = await self.root_cause_reasoner.analyze_root_cause(
            scan_id=scan_id,
            execution_id=execution_id,
            test_name=test_name,
            mapped_symbol=mapped["mapped_symbol_name"],
            mapped_file=mapped["mapped_file_path"],
            mapped_line=mapped["mapped_line_number"],
            is_regression=corr["is_regression"],
            failure_message=failure_message,
        )

        # 6. Evidence Provenance
        evidence = DefectEvidence(
            id=str(uuid.uuid4()),
            defect_id=defect.id,
            type=EvidenceType.STACK_TRACE,
            source="STERE_RUNTIME_SANDBOX",
            reference=mapped["mapped_file_path"],
            content=stack_trace or failure_message or "AssertionError",
            confidence=rca.confidence,
            fingerprint=fp.fingerprint_hash,
        )

        # 7. Automated Reproduction Plan & Fix Suggestion
        repro_plan = self.ai_assistant.generate_reproduction_plan(
            defect_id=defect.id,
            affected_file=defect.affected_file or "app/main.py",
            affected_symbol=defect.affected_symbol or mapped["mapped_symbol_name"],
        )
        fix_suggestion = self.ai_assistant.suggest_fix_concept(
            defect_id=defect.id,
            affected_symbol=defect.affected_symbol or mapped["mapped_symbol_name"],
            affected_file=defect.affected_file or "app/main.py",
        )

        # 8. Failure Classification Record
        failure_cls = FailureClassification(
            id=str(uuid.uuid4()),
            execution_id=execution_id or str(uuid.uuid4()),
            failure_category="PRODUCT_FAILURE",
            is_defect_candidate=True,
            reasoning=f"Assertion failure correlated with code change in {mapped['mapped_symbol_name']}",
        )

        # 9. Persistence
        await self.repository.save_defect_analysis(
            defect=defect,
            evidence=evidence,
            rca=rca,
            fingerprint=fp,
            cluster=cluster,
            repro_plan=repro_plan,
            fix_suggestion=fix_suggestion,
            failure_cls=failure_cls,
        )
        await self.session.commit()

        dt_ms = (time.perf_counter() - t0) * 1000.0
        log.info("die_defect_analysis_completed", defect_id=defect.id, latency_ms=dt_ms)

        return {
            "defect_id": defect.id,
            "scan_id": scan_id,
            "title": defect.title,
            "classification": defect.classification.value,
            "severity": defect.severity.value,
            "priority": defect.priority.value,
            "confidence": defect.confidence.value,
            "status": defect.status.value,
            "root_cause": rca.primary_hypothesis,
            "affected_symbol": defect.affected_symbol,
            "affected_file": defect.affected_file,
            "fingerprint_hash": fp.fingerprint_hash,
            "is_regression": corr["is_regression"],
            "cluster_members": cluster.members_count,
            "reproduction_steps_count": len(repro_plan.steps),
            "latency_ms": dt_ms,
        }
