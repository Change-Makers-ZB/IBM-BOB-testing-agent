"""
Async database repository for Phase 17: Runtime Intelligence, Anomaly Detection & Incident Correlation.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any, Sequence

from sqlalchemy import select, func, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.runtime_engine import (
    Anomaly,
    AnomalyConfidence,
    AnomalyType,
    ErrorBudget,
    Incident,
    IncidentCluster,
    IncidentEvidence,
    IncidentImpact,
    IncidentPriority,
    IncidentSeverity,
    IncidentStatus,
    IncidentTimeline,
    LogLevel,
    MitigationRecommendation,
    MitigationType,
    PerformanceRegression,
    PostIncidentReview,
    RootCauseHypothesisType,
    RuntimeAuditEvent,
    RuntimeBaseline,
    RuntimeDependency,
    RuntimeEventRecord,
    RuntimeEventType,
    RuntimeLog,
    RuntimeMetric,
    RuntimeService,
    RuntimeSpan,
    RuntimeTrace,
    SecurityIncident,
    SLOBreach,
    SLODefinition,
    TelemetryEvent,
    TelemetryType,
)


class RuntimeRepository:
    """Async repository providing complete database persistence for Phase 17 Runtime Intelligence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # --- Services & Dependencies ---

    async def get_or_create_service(
        self,
        *,
        project_id: str = "proj-default",
        name: str = "api-gateway",
        environment: str = "production",
        owner: str = "platform-team",
        criticality: str = "HIGH",
        repository_id: str | None = None,
    ) -> RuntimeService:
        stmt = select(RuntimeService).where(
            RuntimeService.project_id == project_id,
            RuntimeService.name == name,
            RuntimeService.environment == environment,
        )
        res = await self.session.execute(stmt)
        service = res.scalar_one_or_none()
        if not service:
            service = RuntimeService(
                project_id=project_id,
                name=name,
                environment=environment,
                owner=owner,
                criticality=criticality,
                repository_id=repository_id,
            )
            self.session.add(service)
            await self.session.flush()
        return service

    async def list_services(self, project_id: str, environment: str = "production") -> Sequence[RuntimeService]:
        stmt = select(RuntimeService).where(
            RuntimeService.project_id == project_id,
            RuntimeService.environment == environment,
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def add_dependency(
        self,
        source_service_id: str,
        target_name: str,
        target_type: str = "SERVICE",
        health_status: str = "HEALTHY",
    ) -> RuntimeDependency:
        dep = RuntimeDependency(
            source_service_id=source_service_id,
            target_service_name=target_name,
            target_type=target_type,
            health_status=health_status,
        )
        self.session.add(dep)
        await self.session.flush()
        return dep

    async def list_dependencies(self, service_id: str) -> Sequence[RuntimeDependency]:
        stmt = select(RuntimeDependency).where(RuntimeDependency.source_service_id == service_id)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- Telemetry Ingestion ---

    async def save_telemetry_event(self, event: TelemetryEvent) -> TelemetryEvent:
        self.session.add(event)
        await self.session.commit()
        return event

    async def save_runtime_log(self, log: RuntimeLog) -> RuntimeLog:
        self.session.add(log)
        await self.session.commit()
        return log

    async def save_runtime_metric(self, metric: RuntimeMetric) -> RuntimeMetric:
        self.session.add(metric)
        await self.session.commit()
        return metric

    async def save_runtime_trace(self, trace: RuntimeTrace, spans: list[RuntimeSpan]) -> RuntimeTrace:
        self.session.add(trace)
        for s in spans:
            self.session.add(s)
        await self.session.commit()
        return trace

    async def list_logs(self, service: str, limit: int = 50) -> Sequence[RuntimeLog]:
        stmt = select(RuntimeLog).where(RuntimeLog.service == service).order_by(RuntimeLog.timestamp.desc()).limit(limit)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def list_metrics(self, service: str, metric_name: str | None = None, limit: int = 100) -> Sequence[RuntimeMetric]:
        stmt = select(RuntimeMetric).where(RuntimeMetric.service == service)
        if metric_name:
            stmt = stmt.where(RuntimeMetric.name == metric_name)
        stmt = stmt.order_by(RuntimeMetric.timestamp.desc()).limit(limit)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def list_traces(self, service: str, limit: int = 50) -> Sequence[RuntimeTrace]:
        stmt = select(RuntimeTrace).where(RuntimeTrace.service == service).order_by(RuntimeTrace.start_time.desc()).limit(limit)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- Baselines & Anomaly Detection ---

    async def save_baseline(self, baseline: RuntimeBaseline) -> RuntimeBaseline:
        self.session.add(baseline)
        await self.session.commit()
        return baseline

    async def get_latest_baseline(self, service: str, environment: str = "production") -> RuntimeBaseline | None:
        stmt = select(RuntimeBaseline).where(
            RuntimeBaseline.service == service,
            RuntimeBaseline.environment == environment,
        ).order_by(RuntimeBaseline.computed_at.desc()).limit(1)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def save_anomaly(self, anomaly: Anomaly) -> Anomaly:
        self.session.add(anomaly)
        await self.session.commit()
        return anomaly

    async def list_anomalies(self, project_id: str, environment: str = "production") -> Sequence[Anomaly]:
        stmt = select(Anomaly).where(
            Anomaly.project_id == project_id,
            Anomaly.environment == environment,
        ).order_by(Anomaly.detected_at.desc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- Incidents & Correlation ---

    async def create_incident(
        self,
        *,
        project_id: str,
        environment: str = "production",
        title: str,
        description: str,
        severity: IncidentSeverity = IncidentSeverity.SEV2,
        priority: IncidentPriority = IncidentPriority.P2,
        status: IncidentStatus = IncidentStatus.DETECTED,
        affected_services: list[str] | None = None,
        affected_release_id: str | None = None,
        affected_deployment_id: str | None = None,
        likely_root_cause: str = "UNKNOWN",
        confidence: float = 0.85,
    ) -> Incident:
        inc = Incident(
            project_id=project_id,
            environment=environment,
            title=title,
            description=description,
            severity=severity,
            priority=priority,
            status=status,
            affected_services=affected_services or [],
            affected_release_id=affected_release_id,
            affected_deployment_id=affected_deployment_id,
            likely_root_cause=likely_root_cause,
            confidence=confidence,
        )
        self.session.add(inc)
        await self.session.commit()
        return inc

    async def get_incident(self, incident_id: str) -> Incident | None:
        stmt = select(Incident).where(Incident.id == incident_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def list_incidents(self, project_id: str, environment: str = "production") -> Sequence[Incident]:
        stmt = select(Incident).where(
            Incident.project_id == project_id,
            Incident.environment == environment,
        ).order_by(Incident.created_at.desc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def add_incident_timeline(
        self, incident_id: str, event_type: str, description: str, source: str = "system"
    ) -> IncidentTimeline:
        timeline = IncidentTimeline(
            incident_id=incident_id,
            event_type=event_type,
            description=description,
            source=source,
        )
        self.session.add(timeline)
        await self.session.commit()
        return timeline

    async def list_incident_timeline(self, incident_id: str) -> Sequence[IncidentTimeline]:
        stmt = select(IncidentTimeline).where(IncidentTimeline.incident_id == incident_id).order_by(IncidentTimeline.timestamp.asc())
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def add_incident_evidence(
        self, incident_id: str, evidence_type: str, title: str, source: str, details: dict[str, Any]
    ) -> IncidentEvidence:
        ev = IncidentEvidence(
            incident_id=incident_id,
            evidence_type=evidence_type,
            title=title,
            source=source,
            details=details,
        )
        self.session.add(ev)
        await self.session.commit()
        return ev

    async def list_incident_evidence(self, incident_id: str) -> Sequence[IncidentEvidence]:
        stmt = select(IncidentEvidence).where(IncidentEvidence.incident_id == incident_id)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def save_mitigation_recommendation(self, rec: MitigationRecommendation) -> MitigationRecommendation:
        self.session.add(rec)
        await self.session.commit()
        return rec

    async def list_mitigations(self, incident_id: str) -> Sequence[MitigationRecommendation]:
        stmt = select(MitigationRecommendation).where(MitigationRecommendation.incident_id == incident_id)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- SLOs & Error Budgets ---

    async def create_slo(self, slo: SLODefinition) -> SLODefinition:
        self.session.add(slo)
        await self.session.flush()
        return slo

    async def list_slos(self, service: str | None = None) -> Sequence[SLODefinition]:
        stmt = select(SLODefinition)
        if service:
            stmt = stmt.where(SLODefinition.service == service)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def save_error_budget(self, budget: ErrorBudget) -> ErrorBudget:
        self.session.add(budget)
        await self.session.flush()
        return budget

    async def save_performance_regression(self, reg: PerformanceRegression) -> PerformanceRegression:
        self.session.add(reg)
        await self.session.flush()
        return reg

    async def list_performance_regressions(self, release_id: str) -> Sequence[PerformanceRegression]:
        stmt = select(PerformanceRegression).where(PerformanceRegression.release_id == release_id)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    # --- Audit Event ---

    async def add_audit_event(self, actor: str, action: str, details: dict[str, Any]) -> RuntimeAuditEvent:
        audit = RuntimeAuditEvent(actor=actor, action=action, details=details)
        self.session.add(audit)
        await self.session.flush()
        return audit
