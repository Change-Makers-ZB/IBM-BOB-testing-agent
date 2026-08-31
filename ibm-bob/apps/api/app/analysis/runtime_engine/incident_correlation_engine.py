"""
Incident Correlation, Root Cause Hypothesis & SLO Management Engine.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.runtime_engine import (
    Anomaly,
    AnomalyType,
    ErrorBudget,
    Incident,
    IncidentImpact,
    IncidentPriority,
    IncidentSeverity,
    IncidentStatus,
    MitigationRecommendation,
    MitigationType,
    PerformanceRegression,
    RootCauseHypothesisType,
    SLOBreach,
    SLODefinition,
    SLOMetricType,
    SLOPolicy,
)
from app.repositories.runtime_repository import RuntimeRepository


class IncidentCorrelationEngine:
    """Clusters anomalies into incidents, scores root cause hypotheses, tracks SLOs & error budgets."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = RuntimeRepository(session)

    async def correlate_anomalies_to_incident(
        self,
        *,
        project_id: str = "proj-default",
        environment: str = "production",
        anomalies: list[Anomaly],
        release_id: str | None = None,
        deployment_id: str | None = None,
    ) -> Incident | None:
        """Correlate multiple anomalies into a single aggregated incident."""
        if not anomalies:
            return None

        affected_services = list(set(a.service for a in anomalies))
        primary_anomaly = anomalies[0]

        # Determine Incident Severity
        has_error_spike = any(a.anomaly_type == AnomalyType.ERROR_SPIKE for a in anomalies)
        has_dep_failure = any(a.anomaly_type == AnomalyType.DEPENDENCY_ANOMALY for a in anomalies)

        if has_error_spike and release_id:
            sev = IncidentSeverity.SEV1
            prio = IncidentPriority.P1
            title = f"Release-Correlated Error Spike on {', '.join(affected_services)}"
        elif has_dep_failure:
            sev = IncidentSeverity.SEV2
            prio = IncidentPriority.P2
            title = f"Downstream Dependency Failure affecting {', '.join(affected_services)}"
        else:
            sev = IncidentSeverity.SEV3
            prio = IncidentPriority.P3
            title = f"Runtime Performance Degradation on {', '.join(affected_services)}"

        # Evaluate Root Cause Hypothesis
        if release_id and has_error_spike:
            likely_cause = RootCauseHypothesisType.NEW_RELEASE.value
            confidence = 0.92
        elif has_dep_failure:
            likely_cause = RootCauseHypothesisType.EXTERNAL_SERVICE.value
            confidence = 0.88
        else:
            likely_cause = RootCauseHypothesisType.INFRASTRUCTURE.value
            confidence = 0.75

        inc = await self.repo.create_incident(
            project_id=project_id,
            environment=environment,
            title=title,
            description=f"Correlated {len(anomalies)} anomalies across services: {', '.join(affected_services)}",
            severity=sev,
            priority=prio,
            status=IncidentStatus.DETECTED,
            affected_services=affected_services,
            affected_release_id=release_id,
            affected_deployment_id=deployment_id,
            likely_root_cause=likely_cause,
            confidence=confidence,
        )

        # Build timeline entries
        await self.repo.add_incident_timeline(
            inc.id, "ANOMALY_DETECTED", f"Detected primary anomaly {primary_anomaly.anomaly_type.value} on {primary_anomaly.service}"
        )
        if release_id:
            await self.repo.add_incident_timeline(
                inc.id, "RELEASE_CORRELATED", f"Incident temporally correlated with Release ID {release_id}"
            )
        await self.repo.add_incident_timeline(
            inc.id, "INCIDENT_CREATED", f"Created Incident {inc.id} with Severity {sev.value}"
        )

        # Build Evidence
        for a in anomalies:
            await self.repo.add_incident_evidence(
                inc.id,
                evidence_type=a.anomaly_type.value,
                title=f"Telemetry Anomaly on {a.service}",
                source="AnomalyDetectionEngine",
                details={
                    "baseline": a.baseline_value,
                    "current": a.current_value,
                    "confidence": a.confidence.value,
                },
            )

        # Generate Mitigation Recommendation
        if likely_cause == RootCauseHypothesisType.NEW_RELEASE.value:
            rec = MitigationRecommendation(
                incident_id=inc.id,
                recommendation_type=MitigationType.ROLLBACK_CANDIDATE,
                reason=f"Strong temporal and code correlation with release {release_id}. Recommend automated canary rollback.",
                risk_level="MEDIUM",
                requires_approval=True,
            )
            await self.repo.save_mitigation_recommendation(rec)

        return inc

    async def evaluate_slo_and_error_budget(
        self,
        service: str,
        current_availability_pct: float,
    ) -> dict[str, Any]:
        """Evaluate SLO target compliance and consume error budget."""
        slo = SLODefinition(
            service=service,
            metric_type=SLOMetricType.AVAILABILITY,
            target_pct=99.9,
            window="30d",
        )
        await self.repo.create_slo(slo)

        consumed = round(max(0.0, 100.0 - current_availability_pct), 3)
        remaining = round(max(0.0, 0.1 - consumed), 3)
        breached = current_availability_pct < slo.target_pct

        budget = ErrorBudget(
            slo_id=slo.id,
            allowed_failure_pct=0.1,
            consumed_failure_pct=consumed,
            remaining_budget_pct=remaining,
            policy=SLOPolicy.BLOCK_RELEASE if remaining <= 0.0 else SLOPolicy.WARN,
        )
        await self.repo.save_error_budget(budget)

        if breached:
            breach = SLOBreach(
                slo_id=slo.id,
                observed_value=current_availability_pct,
                target_value=slo.target_pct,
                severity="HIGH" if remaining <= 0.0 else "MEDIUM",
            )
            self.session.add(breach)
            await self.session.flush()

        return {
            "slo_id": slo.id,
            "target_pct": slo.target_pct,
            "current_availability_pct": current_availability_pct,
            "breached": breached,
            "consumed_error_budget": consumed,
            "remaining_error_budget": remaining,
            "policy_action": budget.policy.value,
        }
