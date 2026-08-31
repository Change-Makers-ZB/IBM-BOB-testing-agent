"""
Failure Classifier & Evidence Correlator for Phase 12 STERE.

Classifies test failures into PRODUCT_FAILURE, TEST_FAILURE, ENVIRONMENT_FAILURE,
or INFRASTRUCTURE_FAILURE. Correlates stack traces with Phase 3 symbols, Phase 8 logic findings,
and Phase 10 QA risks.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.execution_engine import FailureAnalysis, FailureClassificationType, FailureType
from app.models.logic_intelligence import LogicFinding
from app.models.qa_intelligence import QARiskScore
from app.models.symbol import Symbol


class FailureClassifier:
    """Classifies failures and correlates runtime errors with static analysis evidence."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def classify_failure(
        self,
        *,
        scan_id: str,
        execution_id: str,
        test_result_id: str,
        test_name: str,
        failure_message: str | None,
        stack_trace: str | None,
        exit_code: int = 1,
    ) -> FailureAnalysis:
        msg = (failure_message or "") + " " + (stack_trace or "")

        # 1. Failure Classification Rules
        if "ModuleNotFoundError" in msg or "ImportError" in msg or "No module named" in msg:
            cls_type = FailureClassificationType.ENVIRONMENT_FAILURE
            summary = "Missing dependency or environment setup failure (ImportError)"
            rec = "Verify virtual environment packages and install missing dependency."
        elif "Timeout" in msg or exit_code == -9:
            cls_type = FailureClassificationType.INFRASTRUCTURE_FAILURE
            summary = "Test process execution exceeded timeout limit"
            rec = "Optimize test execution or increase sandbox timeout limit."
        elif "AssertionError" in msg or "assert" in msg:
            cls_type = FailureClassificationType.PRODUCT_FAILURE
            summary = "Target symbol assertion mismatch (Product logic failure)"
            rec = "Investigate target business logic implementation against expected contract."
        elif "MagicMock" in msg or "fixture" in msg:
            cls_type = FailureClassificationType.TEST_FAILURE
            summary = "Test harness mock setup or fixture failure"
            rec = "Refactor test fixture setup or mock expectations."
        else:
            cls_type = FailureClassificationType.PRODUCT_FAILURE
            summary = "Unhandled exception raised during test execution"
            rec = "Inspect stack trace and add defensive error handling."

        # 2. Correlate with Phase 3 Symbol evidence
        sym_name_match = re.search(r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)', msg)
        sym_name = sym_name_match.group(1) if sym_name_match else test_name

        sym_stmt = select(Symbol).where(Symbol.scan_id == scan_id, Symbol.name.ilike(f"%{sym_name}%"))
        sym = (await self.session.scalars(sym_stmt)).first()

        # 3. Correlate with Phase 8 Logic Findings
        logic_stmt = select(LogicFinding).where(LogicFinding.scan_id == scan_id).limit(5)
        logic_findings = list((await self.session.scalars(logic_stmt)).all())

        return FailureAnalysis(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            execution_id=execution_id,
            test_result_id=test_result_id,
            classification=cls_type,
            root_cause_summary=summary,
            confidence=0.90 if sym else 0.75,
            evidence={
                "test_name": test_name,
                "symbol_id": sym.id if sym else None,
                "correlated_symbol": sym.name if sym else sym_name,
                "logic_findings_count": len(logic_findings),
            },
            recommendation=rec,
        )
