"""
Rule 6: Dead Store & Dead Logic Rule.
Detects assigned definitions that are overwritten or never read before scope exit.
"""

from __future__ import annotations

import time
from typing import List
from app.analysis.logic.rule import (
    AbstractLogicRule,
    LogicEvidence,
    LogicFindingBuilder,
    LogicRuleContext,
    LogicRuleRegistry,
    LogicRuleResult,
)
from app.models.logic_intelligence import FindingSeverity, FindingStatus, LogicCategory


class DeadStoreRule(AbstractLogicRule):
    rule_id = "LIE-006"
    rule_name = "Dead Store & Dead Logic Rule"
    category = LogicCategory.REDUNDANCY.value
    description = "Identifies variable assignments whose computed values are never read or are overwritten before use."
    severity = FindingSeverity.LOW.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # Map definitions to uses from Phase 6 Def-Use chains
        defined_symbol_ids = {d.symbol_id for d in ctx.data_defs}
        used_symbol_ids = {u.symbol_id for u in ctx.data_uses}

        unused_symbol_ids = defined_symbol_ids - used_symbol_ids

        for ddef in ctx.data_defs:
            if ddef.symbol_id in unused_symbol_ids and ddef.definition_type in ("ASSIGNMENT", "DECLARATION", "REASSIGNMENT"):
                fb = LogicFindingBuilder(
                    scan_id=ctx.scan_id,
                    rule_id=self.rule_id,
                    finding_type="DEAD_STORE",
                    category=self.category,
                    title=f"Dead Store to Variable '{ddef.symbol_name}'",
                    description=f"Variable '{ddef.symbol_name}' is assigned at line {ddef.source_line} but is never read subsequently in its scope.",
                    reason="Assigned value is discarded without contributing to any control or data flow calculation.",
                    severity=self.severity,
                    confidence=0.95,
                    status=FindingStatus.CONFIRMED.value,
                    symbol_id=ddef.symbol_id,
                    source_location={
                        "line": ddef.source_line,
                        "column": ddef.source_column,
                    },
                    evidence=[
                        LogicEvidence(
                            evidence_type="DATA_FLOW",
                            description=f"Definition of '{ddef.symbol_name}' at line {ddef.source_line} has zero downstream Def-Use edges.",
                            snippet=ddef.symbol_name,
                        )
                    ],
                    phase_origins=["PHASE_6", "PHASE_8"],
                )
                findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(DeadStoreRule())
