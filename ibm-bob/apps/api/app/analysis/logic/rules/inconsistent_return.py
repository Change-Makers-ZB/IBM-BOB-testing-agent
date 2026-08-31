"""
Rule 7: Inconsistent Return Rule.
Detects missing return paths or inconsistent return value types across function exit branches.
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


class InconsistentReturnRule(AbstractLogicRule):
    rule_id = "LIE-007"
    rule_name = "Inconsistent Return Rule"
    category = LogicCategory.RETURN_FLOW.value
    description = "Detects functions with execution paths that omit return statements or return inconsistent value types."
    severity = FindingSeverity.MEDIUM.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # Inspect AST function entities
        for entity in ctx.ast_entities:
            if entity.entity_type in ("FUNCTION_DEF", "METHOD_DEF", "FUNCTION"):
                meta = entity.entity_metadata or {}
                has_return = meta.get("has_return", False)
                has_implicit_fallthrough = meta.get("has_implicit_fallthrough", False)

                if has_return and has_implicit_fallthrough:
                    fb = LogicFindingBuilder(
                        scan_id=ctx.scan_id,
                        rule_id=self.rule_id,
                        finding_type="INCONSISTENT_RETURN",
                        category=self.category,
                        title=f"Inconsistent Return Path in Function '{entity.name}'",
                        description=f"Function '{entity.name}' contains explicit return statements but allows execution to fall through without returning a value on alternative paths.",
                        reason="Implicit None/undefined return value on fallthrough path creates caller contract inconsistency.",
                        severity=self.severity,
                        confidence=0.85,
                        status=FindingStatus.PROBABLE.value,
                        file_id=entity.file_id,
                        symbol_id=getattr(entity, "symbol_id", None),
                        function_id=entity.id,
                        source_location={
                            "file_id": entity.file_id,
                            "line": entity.start_line,
                            "column": entity.start_column,
                        },
                        evidence=[
                            LogicEvidence(
                                evidence_type="AST",
                                description=f"Function '{entity.name}' defined at line {entity.start_line} contains partial return coverage.",
                                snippet=entity.name,
                            )
                        ],
                        phase_origins=["PHASE_2", "PHASE_5", "PHASE_8"],
                    )
                    findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(InconsistentReturnRule())
