"""
FastAPI REST API router for Phase 17: Production Observability, Runtime Intelligence, Anomaly Detection & Incident Correlation.
"""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.runtime_engine.ai_incident_assistant import IncidentAssistant
from app.analysis.runtime_engine.anomaly_detection_engine import AnomalyDetectionEngine
from app.analysis.runtime_engine.incident_correlation_engine import IncidentCorrelationEngine
from app.analysis.runtime_engine.master_runtime_orchestrator import MasterRuntimeOrchestrator
from app.analysis.runtime_engine.observability_provider import OpenTelemetryProvider, PrometheusProvider, StructuredLogProvider
from app.analysis.runtime_engine.service_graph_engine import ServiceGraphEngine
from app.analysis.runtime_engine.telemetry_ingestion_engine import TelemetryIngestionEngine
from app.config.database import get_db
from app.repositories.runtime_repository import RuntimeRepository

router = APIRouter(prefix="/runtime", tags=["runtime-intelligence"])


# --- Request Schemas ---

class TelemetryPayloadRequest(BaseModel):
    provider: str = Field(default="opentelemetry")
    payload: dict[str, Any] = Field(default_factory=dict)


class LogIngestRequest(BaseModel):
    service: str = Field(default="api-gateway")
    environment: str = Field(default="production")
    level: str = Field(default="INFO")
    message: str = Field(...)
    trace_id: str | None = None
    request_id: str | None = None
    deployment_id: str | None = None
    release_id: str | None = None


class MetricIngestRequest(BaseModel):
    name: str = Field(default="http_requests_total")
    service: str = Field(default="api-gateway")
    environment: str = Field(default="production")
    value: float = Field(...)
    unit: str = Field(default="count")
    labels: dict[str, Any] = Field(default_factory=dict)


class TraceIngestRequest(BaseModel):
    trace_id: str = Field(...)
    service: str = Field(default="api-gateway")
    operation: str = Field(default="HTTP GET /api/v1/orders")
    duration_ms: float = Field(...)
    status: str = Field(default="OK")
    spans: list[dict[str, Any]] = Field(default_factory=list)
    deployment_id: str | None = None
    release_id: str | None = None


class AnomalyDetectRequest(BaseModel):
    project_id: str = Field(default="proj-default")
    service: str = Field(default="api-gateway")
    environment: str = Field(default="production")
    current_error_rate: float = Field(default=0.1)
    current_p95_ms: float = Field(default=45.0)
    current_cpu_pct: float = Field(default=25.0)
    dependency_error: bool = Field(default=False)
    release_id: str | None = None


class IncidentAssistantRequest(BaseModel):
    incident_id: str = Field(...)
    query: str = Field(default="What is the likely root cause?")


# --- Endpoints ---

@router.post("/telemetry", status_code=status.HTTP_201_CREATED)
async def ingest_telemetry(req: TelemetryPayloadRequest, db: AsyncSession = Depends(get_db)):
    if req.provider.lower() == "opentelemetry":
        prov = OpenTelemetryProvider(db)
    elif req.provider.lower() == "prometheus":
        prov = PrometheusProvider(db)
    else:
        prov = StructuredLogProvider(db)
    return await prov.ingest_payload(req.payload)


@router.post("/logs", status_code=status.HTTP_201_CREATED)
async def ingest_log(req: LogIngestRequest, db: AsyncSession = Depends(get_db)):
    engine = TelemetryIngestionEngine(db)
    log = await engine.ingest_log(
        service=req.service,
        environment=req.environment,
        level=req.level,
        message=req.message,
        trace_id=req.trace_id,
        request_id=req.request_id,
        deployment_id=req.deployment_id,
        release_id=req.release_id,
    )
    return {"status": "INGESTED", "log_id": log.id, "fingerprint": log.fingerprint}


@router.post("/metrics", status_code=status.HTTP_201_CREATED)
async def ingest_metric(req: MetricIngestRequest, db: AsyncSession = Depends(get_db)):
    engine = TelemetryIngestionEngine(db)
    m = await engine.ingest_metric(
        name=req.name,
        service=req.service,
        environment=req.environment,
        value=req.value,
        unit=req.unit,
        labels=req.labels,
    )
    return {"status": "INGESTED", "metric_id": m.id}


@router.post("/traces", status_code=status.HTTP_201_CREATED)
async def ingest_trace(req: TraceIngestRequest, db: AsyncSession = Depends(get_db)):
    engine = TelemetryIngestionEngine(db)
    tr = await engine.ingest_trace(
        trace_id=req.trace_id,
        service=req.service,
        operation=req.operation,
        duration_ms=req.duration_ms,
        status=req.status,
        spans=req.spans,
        deployment_id=req.deployment_id,
        release_id=req.release_id,
    )
    return {"status": "INGESTED", "trace_id": tr.id, "spans_count": tr.spans_count}


@router.get("/services")
async def list_services(project_id: str = "proj-default", environment: str = "production", db: AsyncSession = Depends(get_db)):
    repo = RuntimeRepository(db)
    svcs = await repo.list_services(project_id, environment)
    return {"project_id": project_id, "environment": environment, "services": svcs}


@router.get("/services/{service_name}/graph")
async def get_service_graph(service_name: str, project_id: str = "proj-default", environment: str = "production", db: AsyncSession = Depends(get_db)):
    engine = ServiceGraphEngine(db)
    return await engine.build_service_graph(project_id, environment)


@router.post("/anomalies/detect")
async def detect_anomalies(req: AnomalyDetectRequest, db: AsyncSession = Depends(get_db)):
    orch = MasterRuntimeOrchestrator(db)
    return await orch.execute_runtime_pipeline(
        project_id=req.project_id,
        service=req.service,
        environment=req.environment,
        release_id=req.release_id,
        simulated_error_rate=req.current_error_rate,
        simulated_p95_ms=req.current_p95_ms,
        simulated_cpu_pct=req.current_cpu_pct,
        simulated_dep_failure=req.dependency_error,
    )


@router.get("/anomalies")
async def list_anomalies(project_id: str = "proj-default", environment: str = "production", db: AsyncSession = Depends(get_db)):
    repo = RuntimeRepository(db)
    anoms = await repo.list_anomalies(project_id, environment)
    return {"project_id": project_id, "anomalies": anoms}


@router.get("/incidents")
async def list_incidents(project_id: str = "proj-default", environment: str = "production", db: AsyncSession = Depends(get_db)):
    repo = RuntimeRepository(db)
    incs = await repo.list_incidents(project_id, environment)
    return {"project_id": project_id, "incidents": incs}


@router.get("/incidents/{incident_id}")
async def get_incident(incident_id: str, db: AsyncSession = Depends(get_db)):
    repo = RuntimeRepository(db)
    inc = await repo.get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
    timeline = await repo.list_incident_timeline(incident_id)
    evidence = await repo.list_incident_evidence(incident_id)
    mitigations = await repo.list_mitigations(incident_id)
    return {
        "incident": inc,
        "timeline": timeline,
        "evidence": evidence,
        "mitigations": mitigations,
    }


@router.post("/incidents/assistant")
async def query_incident_assistant(req: IncidentAssistantRequest, db: AsyncSession = Depends(get_db)):
    assistant = IncidentAssistant(db)
    return await assistant.investigate_incident(req.incident_id, req.query)


@router.get("/projects/{project_id}/health")
async def get_project_health(project_id: str, environment: str = "production", db: AsyncSession = Depends(get_db)):
    repo = RuntimeRepository(db)
    services = await repo.list_services(project_id, environment)
    anomalies = await repo.list_anomalies(project_id, environment)
    incidents = await repo.list_incidents(project_id, environment)
    return {
        "project_id": project_id,
        "environment": environment,
        "health_status": "HEALTHY" if not incidents else "DEGRADED",
        "total_services": len(services),
        "active_anomalies": len(anomalies),
        "active_incidents": len(incidents),
        "overall_availability_pct": 99.95 if not incidents else 98.4,
    }
