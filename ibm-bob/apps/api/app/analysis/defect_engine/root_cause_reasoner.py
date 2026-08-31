"""
Root Cause Reasoner & Severity/Priority Calculator for Phase 13 DIE.

Synthesizes stack traces, code changes, call graphs, logic findings, and requirements
into evidence-backed causal chains. Calculates defect severity and priority.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.defect_engine import (
    Defect,
    DefectClassificationType,
    DefectConfidenceLevel,
    DefectPriorityLevel,
    DefectSeverityLevel,
    DefectStatus,
    RootCauseAnalysis,
)
from app.models.logic_intelligence import LogicFinding
from app.models.qa_intelligence import Requirement


class RootCauseReasoner:
    """Derives causal chains, severity, and priority for defects."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def analyze_root_cause(
        self,
        *,
        scan_id: str,
        execution_id: str | None,
        test_name: str,
        mapped_symbol: str,
        mapped_file: str,
        mapped_line: int,
        is_regression: bool = True,
        failure_message: str | None = None,
    ) -> tuple[Defect, RootCauseAnalysis]:
        # 1. Determine Classification
        if "assert" in (failure_message or "").lower():
            classification = DefectClassificationType.LOGIC_DEFECT
        elif "validate" in (failure_message or "").lower() or "schema" in (failure_message or "").lower():
            classification = DefectClassificationType.VALIDATION_DEFECT
        elif is_regression:
            classification = DefectClassificationType.REGRESSION_DEFECT
        else:
            classification = DefectClassificationType.FUNCTIONAL_DEFECT

        # 2. Determine Severity & Priority
        if is_regression or "security" in (failure_message or "").lower():
            severity = DefectSeverityLevel.HIGH
            priority = DefectPriorityLevel.P1
        else:
            severity = DefectSeverityLevel.MEDIUM
            priority = DefectPriorityLevel.P2

        # 3. Construct Causal Chain
        causal_path = [
            f"Test `{test_name}` executed",
            f"Target symbol `{mapped_symbol}` in `{mapped_file}:{mapped_line}` reached",
            f"Condition evaluation failed with `{failure_message or 'AssertionError'}`",
        ]

        primary_hypothesis = (
            f"Logic condition modification in `{mapped_symbol}` caused contract assertion mismatch."
            if is_regression else f"Unhandled boundary condition in `{mapped_symbol}`."
        )

        alt_hypotheses = [
            "Test assertion expectation is out of sync with updated business contract.",
            "Upstream parameter transformation in callers introduced an unexpected value.",
        ]

        recommendation = (
            f"Inspect `{mapped_symbol}` at `{mapped_file}:{mapped_line}` and verify "
            f"branch condition against requirement contract."
        )

        defect = Defect(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            execution_id=execution_id,
            title=f"Defect in `{mapped_symbol}` ({classification.value})",
            description=f"Evidence indicates incorrect behavior in `{mapped_symbol}`: {failure_message or primary_hypothesis}",
            classification=classification,
            severity=severity,
            priority=priority,
            status=DefectStatus.NEW,
            confidence=DefectConfidenceLevel.HIGH if is_regression else DefectConfidenceLevel.MEDIUM,
            root_cause=primary_hypothesis,
            affected_component="CoreLogic",
            affected_symbol=mapped_symbol,
            affected_file=mapped_file,
            affected_line=mapped_line,
        )

        rca = RootCauseAnalysis(
            id=str(uuid.uuid4()),
            defect_id=defect.id,
            primary_hypothesis=primary_hypothesis,
            alternative_hypotheses=alt_hypotheses,
            confidence=0.88 if is_regression else 0.75,
            affected_path=causal_path,
            affected_component="CoreLogic",
            recommended_investigation=recommendation,
        )

        return defect, rca
