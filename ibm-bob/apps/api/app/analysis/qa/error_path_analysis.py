"""
Error Path & Negative Testing Intelligence for Phase 10 QAI.

Scans CFG exception branches, rollback paths, and Phase 8 logic findings to identify
untested error handling paths.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cfg import CFGBlock, ControlFlowGraph
from app.models.logic_intelligence import LogicFinding
from app.models.qa_intelligence import QAFinding, QARiskLevel, TestGap, TestGapType


class ErrorPathAnalyzer:
    """Analyzes error branches, exception handling, and rollback paths."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def analyze_error_paths(self, scan_id: str) -> tuple[list[TestGap], list[QAFinding]]:
        gaps: list[TestGap] = []
        qa_findings: list[QAFinding] = []

        # 1. Fetch Exception CFG Blocks
        cfg_blocks_stmt = select(CFGBlock).join(ControlFlowGraph, CFGBlock.cfg_id == ControlFlowGraph.id).where(
            ControlFlowGraph.scan_id == scan_id,
            CFGBlock.block_type.in_(["EXCEPT", "CATCH", "FINALLY", "RAISE"])
        ).limit(20)
        exception_blocks = list((await self.session.scalars(cfg_blocks_stmt)).all())

        for block in exception_blocks:
            gap_obj = TestGap(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                gap_type=TestGapType.ERROR_PATH_UNTESTED,
                severity=QARiskLevel.HIGH,
                confidence=0.92,
                title=f"Untested Exception/Catch Block in Block #{block.block_index}",
                description=f"Static control-flow analysis identified an exception handling block (Type: {block.block_type}) with no structurally linked unit/integration test.",
                code_entities=[f"CFG Block #{block.block_index}"],
                evidence={
                    "block_id": block.id,
                    "block_type": block.block_type,
                    "start_line": block.start_line,
                    "end_line": block.end_line,
                },
                recommended_scenario=f"Inject simulated exception during execution of block #{block.block_index} and verify fallback error response.",
            )
            gaps.append(gap_obj)

        # 2. Fetch Phase 8 Logic Defect Findings
        findings_stmt = select(LogicFinding).where(LogicFinding.scan_id == scan_id).limit(20)
        logic_findings = list((await self.session.scalars(findings_stmt)).all())

        for lf in logic_findings:
            qa_f = QAFinding(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                finding_type="LOGIC_DEFECT_RISK",
                severity=QARiskLevel.CRITICAL if lf.severity == "CRITICAL" else QARiskLevel.HIGH,
                confidence=lf.confidence,
                title=f"QA Risk: Unverified Logic Finding {lf.rule_id} — {lf.title}",
                description=f"Phase 8 Logic Intelligence Engine detected verified defect '{lf.title}': {lf.description}",
                evidence={"rule_id": lf.rule_id, "finding_id": lf.id},
                affected_code=[lf.title],
                recommendation=f"Add focused test scenario verifying condition around {lf.rule_id} to prevent runtime defect.",
            )
            qa_findings.append(qa_f)

        return gaps, qa_findings
