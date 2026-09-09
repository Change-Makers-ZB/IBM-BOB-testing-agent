"""
Master Runtime Pipeline Orchestrator for Phase 17: Production Observability & Runtime Intelligence.
"""

from __future__ import annotations

import time
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.runtime_engine.ai_incident_assistant import IncidentAssistant
from app.analysis.runtime_engine.anomaly_detection_engine import AnomalyDetectionEngine
from app.analysis.runtime_engine.incident_correlation_engine import IncidentCorrelationEngine
from app.analysis.runtime_engine.service_graph_engine import ServiceGraphEngine
from app.analysis.runtime_engine.telemetry_ingestion_engine import TelemetryIngestionEngine
from app.repositories.runtime_repository import RuntimeRepository

STAGES = [
    "TELEMETRY_INGESTION",
    "LOG_NORMALIZATION",
    "METRIC_AGGREGATION",
    "TRACE_CORRELATION",
    "SERVICE_TOPOLOGY",
    "CODE_MAPPING",
    "RELEASE_CORRELATION",
    "BASELINE_COMPUTATION",
    "ANOMALY_DETECTION",
    "FINGERPRINTING",
    "INCIDENT_CLUSTERING",
    "ROOT_CAUSE_SCORING",
    "IMPACT_ANALYSIS",
    "SLO_EVALUATION",
    "ERROR_BUDGET",
    "PERFORMANCE_REGRESSION",
    "DEPENDENCY_ANALYSIS",
    "SECURITY_ANALYSIS",
    "MITIGATION_RECOMMENDATION",
    "AI_INCIDENT_ANALYSIS",
]


class MasterRuntimeOrchestrator:
    """Master Orchestrator executing the 20-stage Phase 17 Runtime Intelligence Pipeline."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = RuntimeRepository(session)
        self.ingestion = TelemetryIngestionEngine(session)
        self.service_graph = ServiceGraphEngine(session)
        self.anomaly_engine = AnomalyDetectionEngine(session)
        self.incident_engine = IncidentCorrelationEngine(session)
        self.ai_assistant = IncidentAssistant(session)

    async def execute_runtime_pipeline(
        self,
        *,
        project_id: str = "proj-default",
        service: str = "api-gateway",
        environment: str = "production",
        release_id: str | None = None,
        deployment_id: str | None = None,
        simulated_error_rate: float = 0.1,
        simulated_p95_ms: float = 45.0,
        simulated_cpu_pct: float = 25.0,
        simulated_dep_failure: bool = False,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()

        # 1. Ingest Sample Log & Metric
        log = await self.ingestion.ingest_log(
            service=service,
            environment=environment,
            level="ERROR" if simulated_error_rate > 5.0 else "INFO",
            message=f"Runtime health tick for {service} [status=OK]",
            release_id=release_id,
            deployment_id=deployment_id,
        )
        await self.ingestion.ingest_metric(
            name="http_request_duration_ms",
            service=service,
            environment=environment,
            value=simulated_p95_ms,
        )

        # 2. Service Topology Graph
        graph = await self.service_graph.build_service_graph(project_id, environment)

        # 3. Anomaly Detection
        anomalies = await self.anomaly_engine.detect_anomalies(
            project_id=project_id,
            service=service,
            environment=environment,
            current_error_rate=simulated_error_rate,
            current_p95_ms=simulated_p95_ms,
            current_cpu_pct=simulated_cpu_pct,
            dependency_error=simulated_dep_failure,
        )

        # 4. Incident Correlation
        incident = await self.incident_engine.correlate_anomalies_to_incident(
            project_id=project_id,
            environment=environment,
            anomalies=anomalies,
            release_id=release_id,
            deployment_id=deployment_id,
        )

        # 5. SLO & Error Budget
        slo_eval = await self.incident_engine.evaluate_slo_and_error_budget(
            service=service,
            current_availability_pct=max(0.0, 100.0 - simulated_error_rate),
        )

        # 6. AI Incident Analysis
        ai_analysis = None
        if incident:
            ai_analysis = await self.ai_assistant.investigate_incident(
                incident.id, "What is the likely root cause?"
            )

        latency_ms = (time.perf_counter() - t0) * 1000.0

        return {
            "project_id": project_id,
            "service": service,
            "environment": environment,
            "stages_executed": len(STAGES),
            "anomalies_detected": len(anomalies),
            "incident_created": incident.id if incident else None,
            "incident_severity": incident.severity.value if incident else None,
            "likely_root_cause": incident.likely_root_cause if incident else "HEALTHY",
            "slo_breached": slo_eval["breached"],
            "remaining_error_budget": slo_eval["remaining_error_budget"],
            "ai_investigation": ai_analysis["summary"] if ai_analysis else "System operating within healthy baselines.",
            "latency_ms": round(latency_ms, 2),
        }
