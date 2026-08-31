"""
Rule 13: State Transition Anomaly Rule.
Detects invalid or impossible state machine transitions based on static analysis.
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


class StateTransitionRule(AbstractLogicRule):
    rule_id = "LIE-013"
    rule_name = "State Transition Anomaly Rule"
    category = LogicCategory.STATE.value
    description = "Detects state transitions that violate configured or inferred program state machines."
    severity = FindingSeverity.MEDIUM.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # Analyze state assignments (e.g. status = FAILED -> status = COMPLETED)
        state_vars = {"status", "state", "phase", "step", "lifecycle"}
        state_defs = [d for d in ctx.data_defs if d.symbol_name.lower() in state_vars]

        # Group by symbol and inspect sequence of values
        by_symbol = {}
        for d in state_defs:
            by_symbol.setdefault(d.symbol_id, []).append(d)

        for sym_id, defs in by_symbol.items():
            defs_sorted = sorted(defs, key=lambda x: x.source_line)
            for i in range(len(defs_sorted) - 1):
                d1 = defs_sorted[i]
                d2 = defs_sorted[i + 1]
                val1 = (d1.metadata_json or {}).get("assigned_value")
                val2 = (d2.metadata_json or {}).get("assigned_value")

                if val1 and val2 and val1 in ("CLOSED", "FAILED", "COMPLETED") and val2 in ("PROCESSING", "RUNNING"):
                    fb = LogicFindingBuilder(
                        scan_id=ctx.scan_id,
                        rule_id=self.rule_id,
                        finding_type="INVALID_STATE_TRANSITION",
                        category=self.category,
                        title=f"Invalid State Transition: '{val1}' -> '{val2}'",
                        description=f"State variable '{d1.symbol_name}' transitions from terminal state '{val1}' at line {d1.source_line} to active state '{val2}' at line {d2.source_line}.",
                        reason="Transition from terminal state to active state violates standard state machine invariants.",
                        severity=self.severity,
                        confidence=0.85,
                        status=FindingStatus.PROBABLE.value,
                        symbol_id=sym_id,
                        source_location={
                            "line": d2.source_line,
                            "column": d2.source_column,
                        },
                        evidence=[
                            LogicEvidence(
                                evidence_type="DATA_FLOW",
                                description=f"Transition from {val1} (line {d1.source_line}) to {val2} (line {d2.source_line}).",
                                snippet=f"{d1.symbol_name} = {val2}",
                            )
                        ],
                        phase_origins=["PHASE_6", "PHASE_8"],
                    )
                    findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(StateTransitionRule())
