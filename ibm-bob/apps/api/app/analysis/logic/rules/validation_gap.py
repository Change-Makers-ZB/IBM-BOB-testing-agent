"""
Rule 11: Validation Gap & Invalidation Rule.
Detects cases where a validated variable is modified or reassigned prior to its critical usage.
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


class ValidationGapRule(AbstractLogicRule):
    rule_id = "LIE-011"
    rule_name = "Validation Gap Rule"
    category = LogicCategory.VALIDATION.value
    description = "Detects variables that undergo input/state validation but are reassigned before critical operation usage."
    severity = FindingSeverity.MEDIUM.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # Find variables with validation conditions
        validated_symbols = {}
        for entity in ctx.ast_entities:
            if entity.entity_type in ("IF_STATEMENT", "CONDITIONAL"):
                meta = entity.entity_metadata or {}
                cond = meta.get("condition")
                if cond:
                    for ddef in ctx.data_defs:
                        if ddef.symbol_name in str(cond):
                            validated_symbols[ddef.symbol_id] = (entity.start_line, str(cond))

        # Check if symbol is reassigned after validation line but before use
        for sym_id, (val_line, val_cond) in validated_symbols.items():
            reassignments = [d for d in ctx.data_defs if d.symbol_id == sym_id and d.definition_type in ("REASSIGNMENT", "ASSIGNMENT") and d.source_line > val_line]
            uses = [u for u in ctx.data_uses if u.symbol_id == sym_id and u.source_line > val_line]

            for reassign in reassignments:
                for use in uses:
                    if reassign.source_line < use.source_line:
                        fb = LogicFindingBuilder(
                            scan_id=ctx.scan_id,
                            rule_id=self.rule_id,
                            finding_type="VALIDATION_INVALIDATED",
                            category=self.category,
                            title=f"Validation Invalidation for Symbol '{use.symbol_name}'",
                            description=f"Variable '{use.symbol_name}' was validated at line {val_line} ('{val_cond}'), but reassigned at line {reassign.source_line} before usage at line {use.source_line}.",
                            reason="Reassignment breaks prior validation assumptions, exposing the operation to unvalidated data.",
                            severity=self.severity,
                            confidence=0.9,
                            status=FindingStatus.PROBABLE.value,
                            symbol_id=sym_id,
                            source_location={
                                "line": use.source_line,
                                "column": use.source_column,
                            },
                            evidence=[
                                LogicEvidence(
                                    evidence_type="DATA_FLOW",
                                    description=f"Validation at line {val_line} invalidated by reassignment at line {reassign.source_line}.",
                                    snippet=val_cond,
                                )
                            ],
                            conditions=[val_cond],
                            phase_origins=["PHASE_2", "PHASE_6", "PHASE_8"],
                        )
                        findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(ValidationGapRule())
