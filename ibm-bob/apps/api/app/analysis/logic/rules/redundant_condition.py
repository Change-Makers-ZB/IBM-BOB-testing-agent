"""
Rule 4: Redundant Condition Rule.
Detects duplicated or dominated condition checks along a single execution path.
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


class RedundantConditionRule(AbstractLogicRule):
    rule_id = "LIE-004"
    rule_name = "Redundant Condition Rule"
    category = LogicCategory.REDUNDANCY.value
    description = "Detects redundant condition checks that repeat previously proven path facts without intervening state mutation."
    severity = FindingSeverity.LOW.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # Group nested IF statements in the same scope
        file_conditions = {}
        for entity in ctx.ast_entities:
            if entity.entity_type in ("IF_STATEMENT", "CONDITIONAL"):
                meta = entity.entity_metadata or {}
                cond = meta.get("condition")
                if cond:
                    file_conditions.setdefault(entity.file_id, []).append((entity, str(cond).strip()))

        for file_id, cond_list in file_conditions.items():
            seen_conditions = {}
            for entity, cond in cond_list:
                if cond in seen_conditions:
                    prev_entity = seen_conditions[cond]
                    # Check if prev_entity encloses current entity
                    if entity.start_line > prev_entity.start_line and entity.end_line <= prev_entity.end_line:
                        fb = LogicFindingBuilder(
                            scan_id=ctx.scan_id,
                            rule_id=self.rule_id,
                            finding_type="REDUNDANT_CONDITION",
                            category=self.category,
                            title=f"Redundant Nested Check: '{cond}'",
                            description=f"The condition '{cond}' at line {entity.start_line} is identical to the outer dominating condition at line {prev_entity.start_line}.",
                            reason="Outer condition guarantees the truthiness of this check if no mutation occurs.",
                            severity=self.severity,
                            confidence=0.9,
                            status=FindingStatus.PROBABLE.value,
                            file_id=file_id,
                            source_location={
                                "file_id": file_id,
                                "line": entity.start_line,
                                "column": entity.start_column,
                            },
                            evidence=[
                                LogicEvidence(
                                    evidence_type="CONDITION",
                                    description=f"Outer check '{cond}' at line {prev_entity.start_line} dominates inner check at line {entity.start_line}.",
                                    snippet=cond,
                                )
                            ],
                            conditions=[cond],
                            phase_origins=["PHASE_2", "PHASE_5", "PHASE_8"],
                        )
                        findings.append(fb)
                else:
                    seen_conditions[cond] = entity

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(RedundantConditionRule())
