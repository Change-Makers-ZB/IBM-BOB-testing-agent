"""
Rule 3: Contradictory Condition Rule.
Detects mutually exclusive/contradictory conditions along a path (e.g. x > 10 AND x < 5).
"""

from __future__ import annotations

import re
import time
from typing import List
from app.analysis.logic.condition_solver import ConditionSolver
from app.analysis.logic.rule import (
    AbstractLogicRule,
    LogicEvidence,
    LogicFindingBuilder,
    LogicRuleContext,
    LogicRuleRegistry,
    LogicRuleResult,
)
from app.models.logic_intelligence import FindingSeverity, FindingStatus, LogicCategory


class ContradictoryConditionRule(AbstractLogicRule):
    rule_id = "LIE-003"
    rule_name = "Contradictory Condition Rule"
    category = LogicCategory.CONTRADICTION.value
    description = "Detects mutually exclusive logic conditions that can never simultaneously evaluate to true."
    severity = FindingSeverity.HIGH.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # 1. Analyze single complex conditions with AND operators (e.g., x > 10 and x < 5)
        for entity in ctx.ast_entities:
            meta = entity.entity_metadata or {}
            cond_str = meta.get("condition")
            if cond_str and (" and " in str(cond_str).lower() or "&&" in str(cond_str)):
                parts = re.split(r'\s+(?:and|&&)\s+', str(cond_str), flags=re.IGNORECASE)
                if len(parts) >= 2:
                    atomic_1 = ConditionSolver.parse_atomic_condition(parts[0])
                    atomic_2 = ConditionSolver.parse_atomic_condition(parts[1])

                    if atomic_1 and atomic_2:
                        is_contra, reason = ConditionSolver.is_contradictory_pair(atomic_1, atomic_2)
                        if is_contra:
                            fb = LogicFindingBuilder(
                                scan_id=ctx.scan_id,
                                rule_id=self.rule_id,
                                finding_type="IMPOSSIBLE_CONDITION",
                                category=self.category,
                                title=f"Contradictory Condition: '{cond_str}'",
                                description=f"The compound condition '{cond_str}' contains mutually exclusive requirements.",
                                reason=reason,
                                severity=self.severity,
                                confidence=1.0,
                                status=FindingStatus.CONFIRMED.value,
                                file_id=entity.file_id,
                                source_location={
                                    "file_id": entity.file_id,
                                    "line": entity.start_line,
                                    "column": entity.start_column,
                                },
                                evidence=[
                                    LogicEvidence(
                                        evidence_type="CONDITION",
                                        description=f"Contradiction between '{parts[0]}' and '{parts[1]}'.",
                                        snippet=cond_str,
                                    )
                                ],
                                conditions=[cond_str],
                                phase_origins=["PHASE_2", "PHASE_5", "PHASE_8"],
                            )
                            findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(ContradictoryConditionRule())
