"""
Release Risk Engine for Phase 16: Multi-Factor Risk Assessment.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.release_engine import ReleaseRisk, RiskLevel


class ReleaseRiskEngine:
    """Calculates multi-factor release risk based on empirical evidence from Phase 1-15."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def calculate_risk(
        self,
        *,
        release_id: str,
        files_changed: int,
        lines_changed: int,
        business_critical: bool = True,
        security_sensitive: bool = False,
        api_impact: bool = False,
        db_migration: bool = False,
        dependency_changes: bool = False,
        test_coverage_pct: float = 85.5,
        open_critical_defects: int = 0,
        open_security_issues: int = 0,
        has_rollback_strategy: bool = True,
    ) -> ReleaseRisk:
        # 1. Change size factor (0..10)
        size_factor = min(10.0, (files_changed * 0.5) + (lines_changed * 0.05))
        complexity_factor = min(10.0, size_factor * 1.2)

        # 2. Criticality & Sensitivity
        criticality_factor = 8.5 if business_critical else 3.0
        security_factor = 9.0 if (security_sensitive or open_security_issues > 0) else 2.0
        api_factor = 7.5 if api_impact else 2.0
        db_factor = 8.0 if db_migration else 1.0
        dep_factor = 6.0 if dependency_changes else 1.0

        # 3. Test Coverage & Defect factors
        cov_factor = max(0.0, (100.0 - test_coverage_pct) / 10.0)
        defect_factor = min(10.0, open_critical_defects * 5.0 + open_security_issues * 4.0)

        # 4. Rollback & Observability
        rollback_factor = 2.0 if has_rollback_strategy else 9.5
        obs_factor = 1.5

        # Weighted score
        weights = [
            (size_factor, 0.10),
            (complexity_factor, 0.10),
            (criticality_factor, 0.15),
            (security_factor, 0.15),
            (api_factor, 0.10),
            (db_factor, 0.10),
            (dep_factor, 0.05),
            (cov_factor, 0.10),
            (defect_factor, 0.10),
            (rollback_factor, 0.05),
        ]
        weighted_score = sum(val * w for val, w in weights)

        if weighted_score >= 7.5:
            level = RiskLevel.CRITICAL
        elif weighted_score >= 5.5:
            level = RiskLevel.HIGH
        elif weighted_score >= 3.5:
            level = RiskLevel.MEDIUM
        else:
            level = RiskLevel.LOW

        reasons = []
        mitigations = []

        if business_critical:
            reasons.append("Modifies core business logic components.")
            mitigations.append("Ensure full dynamic test suite passes and monitor telemetry during rollout.")
        if security_sensitive or open_security_issues > 0:
            reasons.append(f"Security sensitive changes detected ({open_security_issues} open security findings).")
            mitigations.append("Verify static security scan clean status and authentication token scopes.")
        if api_impact:
            reasons.append("Modifies public REST API endpoint signatures.")
            mitigations.append("Verify API backward compatibility and client contract compliance.")
        if db_migration:
            reasons.append("Includes database schema migration script.")
            mitigations.append("Validate migration reversibility and zero-downtime lock duration.")
        if not has_rollback_strategy:
            reasons.append("Missing explicit rollback strategy for release artifacts.")
            mitigations.append("Define automated rollback artifact before proceeding.")

        return ReleaseRisk(
            release_id=release_id,
            risk_level=level,
            numeric_score=round(weighted_score, 2),
            change_size_factor=round(size_factor, 1),
            complexity_factor=round(complexity_factor, 1),
            business_criticality_factor=round(criticality_factor, 1),
            security_sensitivity_factor=round(security_factor, 1),
            api_impact_factor=round(api_factor, 1),
            db_impact_factor=round(db_factor, 1),
            dependency_factor=round(dep_factor, 1),
            test_coverage_factor=round(cov_factor, 1),
            defect_factor=round(defect_factor, 1),
            observability_factor=round(obs_factor, 1),
            rollback_complexity_factor=round(rollback_factor, 1),
            risk_reasons=reasons,
            mitigations=mitigations,
        )
