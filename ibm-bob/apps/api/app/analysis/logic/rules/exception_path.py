"""
Rule 9: Exception Path & Swallowed Exception Rule.
Detects empty catch/except blocks, swallowed errors, and exception path inconsistencies.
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


class ExceptionPathRule(AbstractLogicRule):
    rule_id = "LIE-009"
    rule_name = "Exception Path & Swallowed Exception Rule"
    category = LogicCategory.EXCEPTION.value
    description = "Detects exception handling blocks that silently swallow exceptions without logging or re-throwing."
    severity = FindingSeverity.MEDIUM.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        for entity in ctx.ast_entities:
            if entity.entity_type in ("EXCEPT_CLAUSE", "CATCH_CLAUSE", "TRY_STATEMENT"):
                meta = entity.entity_metadata or {}
                is_empty_catch = meta.get("is_empty", False) or meta.get("statement_count", 1) == 0 or meta.get("is_pass", False)

                if is_empty_catch:
                    fb = LogicFindingBuilder(
                        scan_id=ctx.scan_id,
                        rule_id=self.rule_id,
                        finding_type="SWALLOWED_EXCEPTION",
                        category=self.category,
                        title=f"Swallowed Exception Block at Line {entity.start_line}",
                        description=f"Exception handler block at line {entity.start_line} swallows exceptions silently without logging, handling, or re-throwing.",
                        reason="Silent exception swallowing obscures runtime errors and degrades system diagnostic visibility.",
                        severity=self.severity,
                        confidence=0.95,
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
                                description=f"Empty handler block at line {entity.start_line}.",
                                snippet=entity.name,
                            )
                        ],
                        phase_origins=["PHASE_2", "PHASE_5", "PHASE_8"],
                    )
                    findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(ExceptionPathRule())
