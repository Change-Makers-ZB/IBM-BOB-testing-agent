"""
Rule 5: Nullability Risk Rule.
Detects possible null/None/nil/undefined dereference risks where nullable variables are accessed without prior validation.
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


class NullDereferenceRiskRule(AbstractLogicRule):
    rule_id = "LIE-005"
    rule_name = "Null Dereference Risk Rule"
    category = LogicCategory.NULLABILITY.value
    description = "Identifies member accesses, attribute dereferences, or method calls on variables that may be null or None without defensive checks."
    severity = FindingSeverity.HIGH.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # 1. Identify nullable symbol definitions from Phase 6 Data Flow
        # e.g., definitions assigned None/null or returned from optional calls
        nullable_symbols = set()
        for ddef in ctx.data_defs:
            meta = ddef.metadata_json or {}
            if meta.get("assigned_value") in ("None", "null", "nil", "undefined") or ddef.definition_type == "OPTIONAL_RETURN":
                nullable_symbols.add(ddef.symbol_id)

        # 2. Check for uses of these nullable symbols without null checks
        if nullable_symbols:
            for duse in ctx.data_uses:
                if duse.symbol_id in nullable_symbols and duse.use_type in ("ATTRIBUTE", "RECEIVER", "INDEX"):
                    fb = LogicFindingBuilder(
                        scan_id=ctx.scan_id,
                        rule_id=self.rule_id,
                        finding_type="POSSIBLE_NULL_DEREFERENCE",
                        category=self.category,
                        title=f"Possible Null Dereference of '{duse.symbol_name}'",
                        description=f"Variable '{duse.symbol_name}' is dereferenced ({duse.use_type}) at line {duse.source_line} but may hold a null/None value.",
                        reason=f"Definition assigned None/null without subsequent non-null assertion or guard condition.",
                        severity=self.severity,
                        confidence=0.85,
                        status=FindingStatus.PROBABLE.value,
                        file_id=getattr(duse, "file_id", None),
                        symbol_id=duse.symbol_id,
                        source_location={
                            "line": duse.source_line,
                            "column": duse.source_column,
                        },
                        evidence=[
                            LogicEvidence(
                                evidence_type="DATA_FLOW",
                                description=f"Use type '{duse.use_type}' on symbol '{duse.symbol_name}' at line {duse.source_line}.",
                                snippet=duse.symbol_name,
                            )
                        ],
                        phase_origins=["PHASE_3", "PHASE_6", "PHASE_8"],
                    )
                    findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(NullDereferenceRiskRule())
