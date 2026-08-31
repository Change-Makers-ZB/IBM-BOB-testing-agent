"""
Release Readiness Engine for Phase 16: 11 Readiness Pillars Analysis.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.release_engine import ReadinessState, ReleaseReadiness


class ReleaseReadinessEngine:
    """Evaluates the 11 Readiness Pillars based on empirical evidence from Phase 1-15."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def evaluate_readiness(
        self,
        *,
        release_id: str,
        test_pass_rate_pct: float = 100.0,
        coverage_pct: float = 85.5,
        open_critical_defects: int = 0,
        open_high_defects: int = 0,
        security_blockers: int = 0,
        has_vulnerable_deps: bool = False,
        migration_reversible: bool = True,
        migration_data_loss: bool = False,
        secrets_resolved: bool = True,
        config_drift: bool = False,
        env_healthy: bool = True,
        infra_ready: bool = True,
        monitoring_active: bool = True,
        rollback_ready: bool = True,
        compliance_approved: bool = True,
    ) -> ReleaseReadiness:
        # 1. Test Readiness
        if test_pass_rate_pct < 100.0:
            test_r = ReadinessState.NOT_READY
        elif coverage_pct < 80.0:
            test_r = ReadinessState.READY_WITH_WARNINGS
        else:
            test_r = ReadinessState.READY

        # 2. Defect Readiness
        if open_critical_defects > 0:
            defect_r = ReadinessState.BLOCKED
        elif open_high_defects > 0:
            defect_r = ReadinessState.READY_WITH_WARNINGS
        else:
            defect_r = ReadinessState.READY

        # 3. Security Readiness
        if security_blockers > 0:
            sec_r = ReadinessState.BLOCKED
        else:
            sec_r = ReadinessState.READY

        # 4. Dependency Readiness
        if has_vulnerable_deps:
            dep_r = ReadinessState.READY_WITH_WARNINGS
        else:
            dep_r = ReadinessState.READY

        # 5. Database Readiness
        if migration_data_loss:
            db_r = ReadinessState.BLOCKED
        elif not migration_reversible:
            db_r = ReadinessState.READY_WITH_WARNINGS
        else:
            db_r = ReadinessState.READY

        # 6. Configuration Readiness
        if not secrets_resolved:
            cfg_r = ReadinessState.BLOCKED
        elif config_drift:
            cfg_r = ReadinessState.READY_WITH_WARNINGS
        else:
            cfg_r = ReadinessState.READY

        # 7. Environment Readiness
        env_r = ReadinessState.READY if env_healthy else ReadinessState.NOT_READY

        # 8. Infrastructure Readiness
        infra_r = ReadinessState.READY if infra_ready else ReadinessState.NOT_READY

        # 9. Observability Readiness
        obs_r = ReadinessState.READY if monitoring_active else ReadinessState.READY_WITH_WARNINGS

        # 10. Rollback Readiness
        roll_r = ReadinessState.READY if rollback_ready else ReadinessState.NOT_READY

        # 11. Compliance Readiness
        comp_r = ReadinessState.READY if compliance_approved else ReadinessState.READY_WITH_WARNINGS

        # Overall calculation
        pillars = [test_r, defect_r, sec_r, dep_r, db_r, cfg_r, env_r, infra_r, obs_r, roll_r, comp_r]
        if ReadinessState.BLOCKED in pillars or ReadinessState.NOT_READY in pillars:
            overall = ReadinessState.NOT_READY
        elif ReadinessState.READY_WITH_WARNINGS in pillars:
            overall = ReadinessState.READY_WITH_WARNINGS
        else:
            overall = ReadinessState.READY

        details = {
            "test_pillar": {"pass_rate": test_pass_rate_pct, "coverage": coverage_pct, "status": test_r.value},
            "defect_pillar": {"critical": open_critical_defects, "high": open_high_defects, "status": defect_r.value},
            "security_pillar": {"blockers": security_blockers, "status": sec_r.value},
            "dependency_pillar": {"vulnerabilities": has_vulnerable_deps, "status": dep_r.value},
            "database_pillar": {"reversible": migration_reversible, "data_loss": migration_data_loss, "status": db_r.value},
            "config_pillar": {"secrets_resolved": secrets_resolved, "status": cfg_r.value},
            "environment_pillar": {"healthy": env_healthy, "status": env_r.value},
            "infrastructure_pillar": {"ready": infra_ready, "status": infra_r.value},
            "observability_pillar": {"active": monitoring_active, "status": obs_r.value},
            "rollback_pillar": {"ready": rollback_ready, "status": roll_r.value},
            "compliance_pillar": {"approved": compliance_approved, "status": comp_r.value},
        }

        return ReleaseReadiness(
            release_id=release_id,
            overall_readiness=overall,
            test_readiness=test_r,
            defect_readiness=defect_r,
            security_readiness=sec_r,
            dependency_readiness=dep_r,
            database_readiness=db_r,
            configuration_readiness=cfg_r,
            environment_readiness=env_r,
            infrastructure_readiness=infra_r,
            observability_readiness=obs_r,
            rollback_readiness=roll_r,
            compliance_readiness=comp_r,
            pillar_details=details,
        )
