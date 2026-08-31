"""
Negative Test Generation Engine for Phase 11 ITE.

Derives negative test scenarios targeting invalid inputs, exception paths,
and rollback branches based on static evidence.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cfg import CFGBlock, ControlFlowGraph
from app.models.logic_intelligence import LogicalConditionModel
from app.models.test_engine import TestArtifactType, TestDesign


class NegativeTestEngine:
    """Generates explicit negative test scenarios targeting un-tested invalid paths."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def generate_negative_scenarios(
        self,
        scan_id: str,
        target_name: str,
    ) -> list[TestDesign]:
        negative_designs: list[TestDesign] = []

        # Fetch exception CFG blocks
        cfg_blocks_stmt = select(CFGBlock).join(ControlFlowGraph, CFGBlock.cfg_id == ControlFlowGraph.id).where(
            ControlFlowGraph.scan_id == scan_id,
            CFGBlock.block_type.in_(["EXCEPT", "CATCH", "RAISE"])
        ).limit(5)
        blocks = list((await self.session.scalars(cfg_blocks_stmt)).all())

        # Negative Scenario 1: Null/Missing Parameter Input
        d1 = TestDesign(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            target_name=target_name,
            objective=f"Verify negative error handling when `{target_name}` receives None/Null parameter input",
            test_type=TestArtifactType.NEGATIVE_TEST,
            input_classes=["NULL_INPUT", "MISSING_PARAM"],
            preconditions=["Target component initialized with default configuration"],
            execution_path=[
                f"1. Set target input parameter to None",
                f"2. Invoke `{target_name}` inside exception capture block",
                f"3. Verify ValueError or TypeError is raised cleanly",
            ],
            expected_result=f"`{target_name}` raises TypeError or ValueError without crashing or mutating system state.",
            oracle_summary=f"assert pytest.raises((TypeError, ValueError)) when calling `{target_name}` with None",
            cleanup_steps=["Clear temporary execution state"],
            dependencies=[],
            risk_level="HIGH",
            evidence={"intentionally_exercised_condition": "Null/None parameter injection"},
        )
        negative_designs.append(d1)

        # Negative Scenario 2: Boundary Exception Path
        d2 = TestDesign(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            target_name=target_name,
            objective=f"Verify negative validation failure when `{target_name}` receives out-of-bounds input (-1)",
            test_type=TestArtifactType.BOUNDARY_TEST,
            input_classes=["NEGATIVE_VALUE", "OUT_OF_BOUNDS"],
            preconditions=["Target component initialized"],
            execution_path=[
                f"1. Set target numeric input parameter to -1",
                f"2. Invoke `{target_name}` with out-of-bounds parameter",
                f"3. Verify validation error response or exception is returned",
            ],
            expected_result=f"`{target_name}` rejects out-of-bounds value -1 and returns validation failure.",
            oracle_summary=f"assert result.status == 'VALIDATION_ERROR' or exception raised",
            cleanup_steps=[],
            dependencies=[],
            risk_level="HIGH",
            evidence={
                "intentionally_exercised_condition": "Out-of-bounds negative value -1",
                "cfg_exception_blocks": len(blocks),
            },
        )
        negative_designs.append(d2)

        return negative_designs
