"""
Rule 8: Infinite Loop Risk Rule.
Detects potential non-terminating loops without break, return, throw, or loop variable mutations.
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


class InfiniteLoopRiskRule(AbstractLogicRule):
    rule_id = "LIE-008"
    rule_name = "Infinite Loop Risk Rule"
    category = LogicCategory.TERMINATION.value
    description = "Detects loops with true/constant conditions that lack exit statements (break, return, throw, or exception paths)."
    severity = FindingSeverity.HIGH.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        for entity in ctx.ast_entities:
            if entity.entity_type in ("WHILE_LOOP", "LOOP", "FOR_LOOP"):
                meta = entity.entity_metadata or {}
                is_constant_true = str(meta.get("condition", "")).strip().lower() in ("true", "1", "1 == 1")
                has_exit_statement = meta.get("has_break", False) or meta.get("has_return", False) or meta.get("has_raise", False)

                if is_constant_true and not has_exit_statement:
                    fb = LogicFindingBuilder(
                        scan_id=ctx.scan_id,
                        rule_id=self.rule_id,
                        finding_type="POSSIBLE_NON_TERMINATING_LOOP",
                        category=self.category,
                        title=f"Possible Non-Terminating Loop at Line {entity.start_line}",
                        description=f"Loop at line {entity.start_line} has a constant truthy condition and contains no break, return, or exception exit path.",
                        reason="Static proof of termination is unavailable; loop risks thread starvation or infinite execution.",
                        severity=self.severity,
                        confidence=0.9,
                        status=FindingStatus.PROBABLE.value,
                        file_id=entity.file_id,
                        source_location={
                            "file_id": entity.file_id,
                            "line": entity.start_line,
                            "column": entity.start_column,
                        },
                        evidence=[
                            LogicEvidence(
                                evidence_type="CFG",
                                description=f"Loop construct at line {entity.start_line} with no terminating control flow edge.",
                                snippet=str(meta.get("condition", "True")),
                            )
                        ],
                        conditions=[str(meta.get("condition", "True"))],
                        phase_origins=["PHASE_2", "PHASE_5", "PHASE_8"],
                    )
                    findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(InfiniteLoopRiskRule())
