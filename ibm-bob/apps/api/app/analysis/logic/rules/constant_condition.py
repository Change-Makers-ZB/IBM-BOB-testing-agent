"""
Rule 2: Constant Condition Rule.
Detects literal constant conditions (e.g. if True, while False, if 1 == 1).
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


class ConstantConditionRule(AbstractLogicRule):
    rule_id = "LIE-002"
    rule_name = "Constant Condition Rule"
    category = LogicCategory.CONDITION.value
    description = "Detects boolean expressions that evaluate to constant literal truth values at compile/static time."
    severity = FindingSeverity.INFO.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        constant_literals = {"true", "false", "1", "0", "none", "null"}

        for entity in ctx.ast_entities:
            meta = entity.entity_metadata or {}
            cond = meta.get("condition")
            if cond and str(cond).strip().lower() in constant_literals:
                val = str(cond).strip()
                title = f"Constant Condition Detected: '{val}'"
                finding_type = "CONSTANT_CONDITION"
                desc = f"The conditional expression '{val}' is a static literal constant."

                if val.lower() in ("false", "0", "none", "null") and entity.entity_type in ("WHILE_LOOP", "LOOP"):
                    title = f"Unreachable Loop Body: 'while {val}'"
                    finding_type = "UNREACHABLE_LOOP_BODY"
                    desc = "The loop body will never execute because the loop condition is statically False."

                fb = LogicFindingBuilder(
                    scan_id=ctx.scan_id,
                    rule_id=self.rule_id,
                    finding_type=finding_type,
                    category=self.category,
                    title=title,
                    description=desc,
                    reason=f"Literal value '{val}' does not vary dynamically.",
                    severity=self.severity if finding_type == "CONSTANT_CONDITION" else FindingSeverity.HIGH.value,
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
                            evidence_type="AST",
                            description=f"Literal condition '{val}' attached to {entity.entity_type} at line {entity.start_line}.",
                            snippet=val,
                        )
                    ],
                    conditions=[val],
                    phase_origins=["PHASE_2", "PHASE_8"],
                )
                findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(ConstantConditionRule())
