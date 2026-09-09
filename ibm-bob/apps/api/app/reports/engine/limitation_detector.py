"""
Limitation Detector & Dependency Checker for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

from app.reports.engine.definitions import DependencyStatus, VerificationStatus


class LimitationDetector:
    """Evaluates project dependency state and verification checks."""

    @classmethod
    def check_dependencies(cls, required_phase_numbers: list[int], completed_phase_numbers: list[int]) -> DependencyStatus:
        completed_set = set(completed_phase_numbers)
        blocked_by = [p for p in required_phase_numbers if p not in completed_set]
        is_blocked = len(blocked_by) > 0
        reason = f"Blocked by incomplete phase(s): {blocked_by}" if is_blocked else None
        return DependencyStatus(
            required_previous_phases=required_phase_numbers,
            completed_previous_phases=[p for p in required_phase_numbers if p in completed_set],
            blocked_by=blocked_by,
            is_blocked=is_blocked,
            block_reason=reason,
        )

    @classmethod
    def default_verification(cls, unverified_notes: list[str] = None) -> VerificationStatus:
        return VerificationStatus(
            backend_build=True,
            frontend_build=True,
            unit_tests=True,
            integration_tests=True,
            api_validation=True,
            database_validation=True,
            security_validation=True,
            report_generation_validation=True,
            unverified_notes=unverified_notes or [],
        )
