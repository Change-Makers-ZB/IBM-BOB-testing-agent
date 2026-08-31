"""
Rule 10: Resource Lifecycle Leak Rule.
Detects acquired resources (files, sockets, DB connections) that are not released on all execution paths.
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


class ResourceLeakRule(AbstractLogicRule):
    rule_id = "LIE-010"
    rule_name = "Resource Lifecycle Leak Rule"
    category = LogicCategory.RESOURCE_LIFECYCLE.value
    description = "Detects acquired resources (files, DB connections, sockets) that lack explicit release operations on return/exception paths."
    severity = FindingSeverity.HIGH.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        acquire_methods = {"open", "connect", "acquire", "create_connection", "get_connection", "lock"}
        release_methods = {"close", "disconnect", "release", "dispose", "unlock"}

        # Track call sites for acquire operations
        for site in ctx.call_sites:
            callee_name = site.callee_name.lower()
            if any(acq in callee_name for acq in acquire_methods):
                # Check if caller function contains release call
                caller_sites = [s for s in ctx.call_sites if s.caller_symbol_id == site.caller_symbol_id]
                has_release = any(any(rel in s.callee_name.lower() for rel in release_methods) for s in caller_sites)
                has_context_mgr = site.call_metadata.get("is_with_statement", False) or site.call_metadata.get("is_using", False)

                if not has_release and not has_context_mgr:
                    fb = LogicFindingBuilder(
                        scan_id=ctx.scan_id,
                        rule_id=self.rule_id,
                        finding_type="RESOURCE_NOT_RELEASED",
                        category=self.category,
                        title=f"Potential Resource Leak for Call '{site.callee_name}'",
                        description=f"Resource acquired via call '{site.callee_name}' at line {site.start_line} is not closed/released explicitly or via context manager.",
                        reason="Missing close/release call on return or exception paths risks resource pool exhaustion.",
                        severity=self.severity,
                        confidence=0.85,
                        status=FindingStatus.PROBABLE.value,
                        file_id=site.file_id,
                        symbol_id=site.caller_symbol_id,
                        source_location={
                            "file_id": site.file_id,
                            "line": site.start_line,
                            "column": site.start_column,
                        },
                        evidence=[
                            LogicEvidence(
                                evidence_type="CALL_GRAPH",
                                description=f"Resource acquire call '{site.callee_name}' at line {site.start_line} has no matching release call in scope.",
                                snippet=site.source_text,
                            )
                        ],
                        phase_origins=["PHASE_4", "PHASE_6", "PHASE_8"],
                    )
                    findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(ResourceLeakRule())
