"""
Release Decision Engine for Phase 16: Deterministic Go/No-Go Decision Evaluation.
"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.release_engine import (
    GoNoGoDecision,
    ReadinessState,
    ReleaseDecision,
    ReleaseReadiness,
    ReleaseRisk,
    RiskLevel,
)


class ReleaseDecisionEngine:
    """Evaluates deterministic Go / No-Go decision rules based on readiness, risk, gates, and evidence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def evaluate_decision(
        self,
        *,
        release_id: str,
        readiness: ReleaseReadiness,
        risk: ReleaseRisk,
        has_artifact_mismatch: bool = False,
        missing_approvals: list[str] | None = None,
        expired_authorizations: bool = False,
    ) -> ReleaseDecision:
        blockers: list[str] = []
        warnings: list[str] = []
        recommendations: list[str] = []

        missing_approvals = missing_approvals or []

        # 1. Artifact Integrity
        if has_artifact_mismatch:
            blockers.append("Release artifact commit digest does not match analyzed target commit (ARTIFACT_MISMATCH).")

        # 2. Expired Authorizations
        if expired_authorizations:
            blockers.append("Deployment authorization window has expired.")

        # 3. Approvals
        if missing_approvals:
            blockers.append(f"Missing required release approvals: {', '.join(missing_approvals)}.")

        # 4. Readiness Pillars Checks
        if readiness.test_readiness == ReadinessState.NOT_READY:
            blockers.append("Required regression test suite failed or incomplete.")
        elif readiness.test_readiness == ReadinessState.READY_WITH_WARNINGS:
            warnings.append("Code coverage on modified components is below configured 80% threshold.")

        if readiness.defect_readiness == ReadinessState.BLOCKED:
            blockers.append("Open critical defect detected without approved exception.")

        if readiness.security_readiness == ReadinessState.BLOCKED:
            blockers.append("Critical security vulnerability or secrets leak present.")

        if readiness.database_readiness == ReadinessState.BLOCKED:
            blockers.append("Destructive database migration detected without explicit approval.")
        elif readiness.database_readiness == ReadinessState.READY_WITH_WARNINGS:
            warnings.append("Database migration is non-destructive but lacks automated rollback script.")

        if readiness.rollback_readiness == ReadinessState.NOT_READY:
            blockers.append("Rollback strategy unavailable or incomplete.")

        if readiness.configuration_readiness == ReadinessState.BLOCKED:
            blockers.append("Unresolved environment secrets or invalid configuration reference.")

        # 5. Risk Assessment Warnings
        if risk.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            warnings.append(f"Release risk is {risk.risk_level.value} (Score: {risk.numeric_score}/10).")

        # Decision Evaluation Rule
        if blockers:
            decision = GoNoGoDecision.NO_GO
            recommendations.append("Resolve all blocking conditions and re-run readiness validation pipeline.")
            confidence = "100% Deterministic Evidence (BLOCKED)"
        elif warnings:
            decision = GoNoGoDecision.GO_WITH_WARNINGS
            recommendations.append("Proceed with deployment using CANARY or STAGED strategy while monitoring observability metrics.")
            confidence = "100% Deterministic Evidence (PASS WITH WARNINGS)"
        else:
            decision = GoNoGoDecision.GO
            recommendations.append("Release meets all organizational readiness criteria and is cleared for deployment authorization.")
            confidence = "100% Deterministic Evidence (CLEARED FOR DEPLOYMENT)"

        return ReleaseDecision(
            release_id=release_id,
            decision=decision,
            blocking_conditions=blockers,
            warnings=warnings,
            recommendations=recommendations,
            confidence=confidence,
        )
