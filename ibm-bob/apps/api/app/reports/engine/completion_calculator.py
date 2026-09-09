"""
Completion Calculator for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

from app.reports.engine.definitions import CapabilityStatus, CompletionScore, StatusEnum


class CompletionCalculator:
    """Calculates deterministic overall and breakdown completion scores based on empirical capability evidence."""

    @classmethod
    def calculate_scores(
        cls,
        capabilities: list[CapabilityStatus],
        testing_passed: bool = True,
        artifacts_present: bool = True,
        docs_present: bool = True,
    ) -> CompletionScore:
        required_caps = [c for c in capabilities if c.required]
        total_required = len(required_caps)
        if total_required == 0:
            total_required = len(capabilities) or 1

        completed_required = len([c for c in required_caps if c.status == StatusEnum.COMPLETED])
        impl_pct = round((completed_required / total_required) * 100.0, 1)

        testing_pct = 100.0 if testing_passed else 50.0
        artifacts_pct = 100.0 if artifacts_present else 0.0
        docs_pct = 100.0 if docs_present else 60.0
        integration_pct = impl_pct

        overall = round(
            (impl_pct * 0.50) + (testing_pct * 0.20) + (artifacts_pct * 0.10) + (docs_pct * 0.10) + (integration_pct * 0.10),
            1,
        )

        return CompletionScore(
            overall=overall,
            implementation=impl_pct,
            testing=testing_pct,
            documentation=docs_pct,
            artifacts=artifacts_pct,
            integration=integration_pct,
            formula_explanation=f"Overall = 50% Implementation ({impl_pct}%) + 20% Testing ({testing_pct}%) + 10% Artifacts ({artifacts_pct}%) + 10% Docs ({docs_pct}%) + 10% Integration ({integration_pct}%)",
        )

    @classmethod
    def determine_phase_status(cls, overall_score: float, is_blocked: bool = False, has_failed: bool = False) -> StatusEnum:
        if is_blocked:
            return StatusEnum.BLOCKED
        if has_failed:
            return StatusEnum.FAILED
        if overall_score >= 99.0:
            return StatusEnum.COMPLETED
        if overall_score >= 70.0:
            return StatusEnum.PARTIALLY_COMPLETED
        if overall_score > 0.0:
            return StatusEnum.IN_PROGRESS
        return StatusEnum.NOT_STARTED
