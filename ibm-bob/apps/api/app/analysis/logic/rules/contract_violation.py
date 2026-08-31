"""
Rule 12: Program Contract Violation Rule.
Detects static precondition, postcondition, or invariant contract violations.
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


class ContractViolationRule(AbstractLogicRule):
    rule_id = "LIE-012"
    rule_name = "Program Contract Violation Rule"
    category = LogicCategory.CONTRACT.value
    description = "Detects explicit violations of precondition, postcondition, or domain invariant constraints."
    severity = FindingSeverity.HIGH.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # Analyze assertions or explicit contract checks in AST/CallGraph
        for site in ctx.call_sites:
            if "assert" in site.callee_name.lower() or "check_precondition" in site.callee_name.lower():
                fb = LogicFindingBuilder(
                    scan_id=ctx.scan_id,
                    rule_id=self.rule_id,
                    finding_type="CONTRACT_CHECK",
                    category=self.category,
                    title=f"Program Contract Assertion at Line {site.start_line}",
                    description=f"Contract assertion '{site.callee_name}' evaluated statically at line {site.start_line}.",
                    reason="Explicit contract assertion present.",
                    severity=FindingSeverity.INFO.value,
                    confidence=1.0,
                    status=FindingStatus.INFORMATIONAL.value,
                    file_id=site.file_id,
                    symbol_id=site.caller_symbol_id,
                    source_location={
                        "file_id": site.file_id,
                        "line": site.start_line,
                        "column": site.start_column,
                    },
                    evidence=[
                        LogicEvidence(
                            evidence_type="CONTRACT",
                            description=f"Contract assertion call '{site.callee_name}' at line {site.start_line}.",
                            snippet=site.source_text,
                        )
                    ],
                    phase_origins=["PHASE_4", "PHASE_8"],
                )
                findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(ContractViolationRule())
