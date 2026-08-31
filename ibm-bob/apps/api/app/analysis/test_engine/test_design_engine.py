"""
Test Design Engine for Phase 11 ITE.

Consumes Phase 10 QA intelligence, symbols, CFGs, logic findings, and requirements
to generate structured TestDesign specifications.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.logic_intelligence import LogicalConditionModel
from app.models.qa_intelligence import QARiskScore, Requirement, TestGap
from app.models.symbol import Symbol
from app.models.test_engine import TestArtifactType, TestDesign


class TestDesignEngine:
    """Derives structured test designs from static analysis & QA evidence."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def design_test(
        self,
        *,
        scan_id: str,
        target_name: str,
        test_type: str = "UNIT_TEST",
        requirement_id: str | None = None,
    ) -> TestDesign:
        # 1. Fetch Symbol evidence
        sym_stmt = select(Symbol).where(
            Symbol.scan_id == scan_id,
            Symbol.name.ilike(f"%{target_name}%")
        )
        sym = (await self.session.scalars(sym_stmt)).first()

        file_path = sym.file_path if sym else f"src/{target_name.lower()}.py"
        symbol_kind = getattr(sym, "symbol_kind", "function") if sym else "function"

        # 2. Fetch logical conditions for boundary evidence
        cond_stmt = select(LogicalConditionModel).where(LogicalConditionModel.scan_id == scan_id).limit(10)
        conditions = list((await self.session.scalars(cond_stmt)).all())

        # Determine target mode
        mode_enum = (
            TestArtifactType.API_TEST if "api" in test_type.lower() or "endpoint" in target_name.lower()
            else TestArtifactType.INTEGRATION_TEST if "integration" in test_type.lower()
            else TestArtifactType.BOUNDARY_TEST if "boundary" in test_type.lower()
            else TestArtifactType.NEGATIVE_TEST if "negative" in test_type.lower()
            else TestArtifactType.STATE_TEST if "state" in test_type.lower()
            else TestArtifactType.REGRESSION_TEST if "regression" in test_type.lower()
            else TestArtifactType.UNIT_TEST
        )

        objective = f"Verify operational contract, input parameters, and boundary conditions for `{target_name}` ({symbol_kind})"

        preconditions = [
            f"Component `{target_name}` is initialized with valid runtime environment",
            "Required dependencies and mock providers injected cleanly",
        ]

        input_classes = ["VALID_VALUE", "BOUNDARY_LOWER", "BOUNDARY_UPPER", "NULL_OR_EMPTY"]

        execution_path = [
            f"1. Initialize target entity `{target_name}` from `{file_path}`",
            f"2. Prepare input test fixture parameters matching signature",
            f"3. Invoke `{target_name}` under test harness execution",
            f"4. Capture return payload, side effects, and thrown exceptions",
            f"5. Evaluate oracle assertions against expected contract",
        ]

        expected_result = (
            f"Operation `{target_name}` returns valid output payload matching static declaration schema. "
            f"Handles boundary inputs without throwing unhandled exceptions."
        )

        oracle_summary = f"Assert return value != None and matches expected schema for `{target_name}`."

        design = TestDesign(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            target_name=target_name,
            objective=objective,
            test_type=mode_enum,
            input_classes=input_classes,
            preconditions=preconditions,
            execution_path=execution_path,
            expected_result=expected_result,
            oracle_summary=oracle_summary,
            cleanup_steps=["Reset test environment state", "Clear injected mock counters"],
            dependencies=[sym.file_path] if sym else [],
            risk_level="HIGH" if mode_enum in (TestArtifactType.REGRESSION_TEST, TestArtifactType.NEGATIVE_TEST) else "MEDIUM",
            evidence={
                "symbol_id": sym.id if sym else None,
                "file_path": file_path,
                "symbol_kind": symbol_kind,
                "conditions_count": len(conditions),
            },
        )

        return design
