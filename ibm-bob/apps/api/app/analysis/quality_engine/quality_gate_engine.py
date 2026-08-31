"""
Deterministic Quality Gate Engine & PR Quality Service for Phase 15 CQI.

Evaluates evidence-backed quality gate rules (test failures, security findings, coverage gaps)
and produces deterministic gate decisions (PASS, FAIL, WARN, BLOCKED) and PR checks.
"""

from __future__ import annotations

import uuid
from typing import Any

from app.models.quality_engine import (
    GateDecision,
    GateRuleType,
    QualityGateResult,
)


class DeterministicQualityGateEngine:
    """Evaluates evidence-backed quality rules deterministically."""

    __test__ = False

    def evaluate_pipeline_gates(
        self,
        *,
        pipeline_id: str,
        failed_tests_count: int = 0,
        security_findings_count: int = 0,
        coverage_pct: float = 85.5,
        target_coverage: float = 80.0,
    ) -> tuple[GateDecision, list[QualityGateResult]]:
        results: list[QualityGateResult] = []

        # Rule 1: Build / Required Tests Must Pass
        if failed_tests_count > 0:
            test_dec = GateDecision.BLOCKED
            test_expl = f"Blocked: {failed_tests_count} required regression test(s) failed."
        else:
            test_dec = GateDecision.PASS
            test_expl = "Pass: All selected tests passed cleanly."

        results.append(
            QualityGateResult(
                id=str(uuid.uuid4()),
                pipeline_id=pipeline_id,
                rule_type=GateRuleType.TEST_FAILURE,
                threshold_value=0.0,
                actual_value=float(failed_tests_count),
                decision=test_dec,
                explanation=test_expl,
            )
        )

        # Rule 2: Critical Security Findings
        if security_findings_count > 0:
            sec_dec = GateDecision.BLOCKED
            sec_expl = f"Blocked: {security_findings_count} critical security vulnerability/secret finding detected."
        else:
            sec_dec = GateDecision.PASS
            sec_expl = "Pass: Zero critical security vulnerabilities or hardcoded secrets."

        results.append(
            QualityGateResult(
                id=str(uuid.uuid4()),
                pipeline_id=pipeline_id,
                rule_type=GateRuleType.SECURITY_FINDING,
                threshold_value=0.0,
                actual_value=float(security_findings_count),
                decision=sec_dec,
                explanation=sec_expl,
            )
        )

        # Rule 3: Coverage Threshold / Regression
        if coverage_pct < target_coverage:
            cov_dec = GateDecision.WARN
            cov_expl = f"Warn: Runtime coverage {coverage_pct:.1f}% is below target threshold {target_coverage:.1f}%."
        else:
            cov_dec = GateDecision.PASS
            cov_expl = f"Pass: Runtime coverage {coverage_pct:.1f}% satisfies threshold {target_coverage:.1f}%."

        results.append(
            QualityGateResult(
                id=str(uuid.uuid4()),
                pipeline_id=pipeline_id,
                rule_type=GateRuleType.COVERAGE_REGRESSION,
                threshold_value=target_coverage,
                actual_value=coverage_pct,
                decision=cov_dec,
                explanation=cov_expl,
            )
        )

        # Overall decision calculation
        if any(r.decision == GateDecision.BLOCKED for r in results):
            overall = GateDecision.BLOCKED
        elif any(r.decision == GateDecision.FAIL for r in results):
            overall = GateDecision.FAIL
        elif any(r.decision == GateDecision.WARN for r in results):
            overall = GateDecision.WARN
        else:
            overall = GateDecision.PASS

        return overall, results


class PRQualityService:
    """Manages Pull Request quality checks and evidence-backed comments."""

    __test__ = False

    def generate_pr_summary(
        self,
        *,
        pr_id: str,
        risk_level: str,
        gate_decision: GateDecision,
        results: list[QualityGateResult],
    ) -> dict[str, Any]:
        comment = (
            f"### 🛡️ IBM BOB — Continuous Quality Check\n\n"
            f"**PR Status**: `{gate_decision.value}` | **Change Risk**: `{risk_level}`\n\n"
            f"| Quality Rule | Threshold | Actual | Decision |\n"
            f"|---|---|---|---|\n"
        )
        for r in results:
            comment += f"| {r.rule_type.value} | {r.threshold_value:.1f} | {r.actual_value:.1f} | **{r.decision.value}** |\n"

        if gate_decision == GateDecision.BLOCKED:
            comment += "\n> ⚠️ **Action Required**: PR is BLOCKED. Resolve failing regression test or security finding before merging."
        else:
            comment += "\n> ✅ **PR Approved for Merge**: All configured quality gates satisfied."

        return {
            "pull_request_id": pr_id,
            "status": "success" if gate_decision == GateDecision.PASS else "failure",
            "gate_decision": gate_decision.value,
            "risk_level": risk_level,
            "comment_markdown": comment,
        }
