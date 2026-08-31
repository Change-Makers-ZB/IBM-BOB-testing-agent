"""
Phase 17 ORM Models: Production Observability, Runtime Intelligence, Anomaly Detection, Incident Correlation, and Post-Deployment Quality Engine.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.config.database import Base


# --- Enums ---

class TelemetryType(str, enum.Enum):
    LOGS = "LOGS"
    METRICS = "METRICS"
    TRACES = "TRACES"
    EVENTS = "EVENTS"
    HEALTH_CHECKS = "HEALTH_CHECKS"
    API_RESPONSES = "API_RESPONSES"
    DEPLOYMENT_EVENTS = "DEPLOYMENT_EVENTS"
    INFRASTRUCTURE_EVENTS = "INFRASTRUCTURE_EVENTS"
    SECURITY_EVENTS = "SECURITY_EVENTS"


class LogLevel(str, enum.Enum):
    TRACE = "TRACE"
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    FATAL = "FATAL"


class RuntimeEventType(str, enum.Enum):
    DEPLOYMENT = "DEPLOYMENT"
    RESTART = "RESTART"
    ERROR = "ERROR"
    WARNING = "WARNING"
    SCALING = "SCALING"
    CONFIGURATION_CHANGE = "CONFIGURATION_CHANGE"
    DEPENDENCY_FAILURE = "DEPENDENCY_FAILURE"
    DATABASE_EVENT = "DATABASE_EVENT"
    SECURITY_EVENT = "SECURITY_EVENT"
    HEALTH_CHANGE = "HEALTH_CHANGE"


class AnomalyType(str, enum.Enum):
    ERROR_SPIKE = "ERROR_SPIKE"
    LATENCY_SPIKE = "LATENCY_SPIKE"
    TRAFFIC_ANOMALY = "TRAFFIC_ANOMALY"
    AVAILABILITY_DROP = "AVAILABILITY_DROP"
    RESOURCE_ANOMALY = "RESOURCE_ANOMALY"
    DEPENDENCY_ANOMALY = "DEPENDENCY_ANOMALY"
    DATABASE_ANOMALY = "DATABASE_ANOMALY"
    QUEUE_ANOMALY = "QUEUE_ANOMALY"
    BEHAVIOR_CHANGE = "BEHAVIOR_CHANGE"
    UNKNOWN = "UNKNOWN"


class AnomalyConfidence(str, enum.Enum):
    VERY_HIGH = "VERY_HIGH"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNKNOWN = "UNKNOWN"


class IncidentStatus(str, enum.Enum):
    DETECTED = "DETECTED"
    INVESTIGATING = "INVESTIGATING"
    IDENTIFIED = "IDENTIFIED"
    MITIGATING = "MITIGATING"
    MONITORING = "MONITORING"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REOPENED = "REOPENED"


class IncidentSeverity(str, enum.Enum):
    SEV0 = "SEV0"
    SEV1 = "SEV1"
    SEV2 = "SEV2"
    SEV3 = "SEV3"
    SEV4 = "SEV4"


class IncidentPriority(str, enum.Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class RootCauseHypothesisType(str, enum.Enum):
    NEW_RELEASE = "NEW_RELEASE"
    CODE_CHANGE = "CODE_CHANGE"
    DEPENDENCY_CHANGE = "DEPENDENCY_CHANGE"
    CONFIGURATION_CHANGE = "CONFIGURATION_CHANGE"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    DATABASE = "DATABASE"
    NETWORK = "NETWORK"
    EXTERNAL_SERVICE = "EXTERNAL_SERVICE"
    RESOURCE_EXHAUSTION = "RESOURCE_EXHAUSTION"
    UNKNOWN = "UNKNOWN"


class SLOMetricType(str, enum.Enum):
    AVAILABILITY = "AVAILABILITY"
    LATENCY = "LATENCY"
    ERROR_RATE = "ERROR_RATE"
    THROUGHPUT = "THROUGHPUT"


class SLOPolicy(str, enum.Enum):
    WARN = "WARN"
    BLOCK_RELEASE = "BLOCK_RELEASE"
    ESCALATE = "ESCALATE"


class MitigationType(str, enum.Enum):
    INVESTIGATE = "INVESTIGATE"
    SCALE = "SCALE"
    DISABLE_FEATURE_FLAG = "DISABLE_FEATURE_FLAG"
    ROLLBACK_CANDIDATE = "ROLLBACK_CANDIDATE"
    RESTART_SERVICE = "RESTART_SERVICE"
    RATE_LIMIT = "RATE_LIMIT"
    FAILOVER = "FAILOVER"
    UNKNOWN = "UNKNOWN"


# --- ORM Models ---

class RuntimeService(Base):
    """Runtime service definition within a project."""
    __tablename__ = "runtime_services"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    owner: Mapped[str] = mapped_column(String(128), nullable=False, default="unassigned")
    criticality: Mapped[str] = mapped_column(String(32), nullable=False, default="HIGH")
    repository_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    current_deployment_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_runtime_services_proj_env", "project_id", "environment"),
    )


class RuntimeDependency(Base):
    """Runtime dependency edge between services, databases, or external APIs."""
    __tablename__ = "runtime_dependencies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    source_service_id: Mapped[str] = mapped_column(String(64), ForeignKey("runtime_services.id"), nullable=False)
    target_service_name: Mapped[str] = mapped_column(String(128), nullable=False)
    target_type: Mapped[str] = mapped_column(String(32), nullable=False, default="SERVICE")
    health_status: Mapped[str] = mapped_column(String(32), nullable=False, default="HEALTHY")
    latency_p95_ms: Mapped[float] = mapped_column(Float, default=0.0)
    error_rate_pct: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TelemetryEvent(Base):
    """Normalized raw telemetry envelope."""
    __tablename__ = "telemetry_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), index=True, nullable=False, default="production")
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    instance: Mapped[str] = mapped_column(String(128), nullable=False, default="inst-1")
    telemetry_type: Mapped[TelemetryType] = mapped_column(Enum(TelemetryType), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.utcnow)
    trace_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    span_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    request_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    deployment_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    release_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    severity: Mapped[str] = mapped_column(String(32), nullable=False, default="INFO")
    source: Mapped[str] = mapped_column(String(64), nullable=False, default="opentelemetry")
    fingerprint: Mapped[str] = mapped_column(String(128), index=True, nullable=False, default="")
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_telemetry_events_service_time", "service", "timestamp"),
    )


class RuntimeLog(Base):
    """Structured runtime log entry."""
    __tablename__ = "runtime_logs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.utcnow)
    level: Mapped[LogLevel] = mapped_column(Enum(LogLevel), nullable=False, default=LogLevel.INFO)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_message: Mapped[str] = mapped_column(Text, nullable=False)
    trace_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    request_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    deployment_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    release_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    source: Mapped[str] = mapped_column(String(64), default="app")
    fingerprint: Mapped[str] = mapped_column(String(128), index=True, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RuntimeMetric(Base):
    """Runtime metric measurement."""
    __tablename__ = "runtime_metrics"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.utcnow)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False, default="count")
    labels: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    source: Mapped[str] = mapped_column(String(64), default="prometheus")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RuntimeTrace(Base):
    """Runtime trace header."""
    __tablename__ = "runtime_traces"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # trace_id
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    operation: Mapped[str] = mapped_column(String(128), nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    duration_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="OK")
    spans_count: Mapped[int] = mapped_column(Integer, default=1)
    deployment_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    release_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RuntimeSpan(Base):
    """Runtime span belonging to a trace."""
    __tablename__ = "runtime_spans"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # span_id
    trace_id: Mapped[str] = mapped_column(String(64), ForeignKey("runtime_traces.id"), index=True, nullable=False)
    parent_span_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    service: Mapped[str] = mapped_column(String(128), nullable=False)
    operation: Mapped[str] = mapped_column(String(128), nullable=False)
    duration_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="OK")
    attributes: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RuntimeEventRecord(Base):
    """Runtime discrete lifecycle event."""
    __tablename__ = "runtime_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type: Mapped[RuntimeEventType] = mapped_column(Enum(RuntimeEventType), nullable=False)
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.utcnow)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RuntimeBaseline(Base):
    """Post-deployment runtime metric baseline."""
    __tablename__ = "runtime_baselines"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    window: Mapped[str] = mapped_column(String(32), nullable=False, default="15m")
    p50_latency_ms: Mapped[float] = mapped_column(Float, default=25.0)
    p95_latency_ms: Mapped[float] = mapped_column(Float, default=50.0)
    p99_latency_ms: Mapped[float] = mapped_column(Float, default=100.0)
    error_rate_pct: Mapped[float] = mapped_column(Float, default=0.1)
    request_rate: Mapped[float] = mapped_column(Float, default=100.0)
    availability_pct: Mapped[float] = mapped_column(Float, default=99.9)
    cpu_pct: Mapped[float] = mapped_column(Float, default=20.0)
    memory_pct: Mapped[float] = mapped_column(Float, default=35.0)
    computed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Anomaly(Base):
    """Detected anomaly deviation from baseline."""
    __tablename__ = "anomalies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    anomaly_type: Mapped[AnomalyType] = mapped_column(Enum(AnomalyType), nullable=False)
    confidence: Mapped[AnomalyConfidence] = mapped_column(Enum(AnomalyConfidence), nullable=False, default=AnomalyConfidence.HIGH)
    baseline_value: Mapped[float] = mapped_column(Float, nullable=False)
    current_value: Mapped[float] = mapped_column(Float, nullable=False)
    fingerprint: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    detected_at: Mapped[datetime] = mapped_column(DateTime, index=True, default=datetime.utcnow)


class Incident(Base):
    """Correlated production incident."""
    __tablename__ = "incidents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[IncidentSeverity] = mapped_column(Enum(IncidentSeverity), nullable=False, default=IncidentSeverity.SEV2)
    priority: Mapped[IncidentPriority] = mapped_column(Enum(IncidentPriority), nullable=False, default=IncidentPriority.P2)
    status: Mapped[IncidentStatus] = mapped_column(Enum(IncidentStatus), nullable=False, default=IncidentStatus.DETECTED)
    start_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    affected_services: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_release_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    affected_deployment_id: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True)
    likely_root_cause: Mapped[str] = mapped_column(String(128), default="UNKNOWN")
    confidence: Mapped[float] = mapped_column(Float, default=0.85)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class IncidentImpact(Base):
    """Quantified impact of an incident."""
    __tablename__ = "incident_impacts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id: Mapped[str] = mapped_column(String(64), ForeignKey("incidents.id"), index=True, nullable=False)
    affected_services: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_apis: Mapped[list[str]] = mapped_column(JSON, default=list)
    affected_requests_count: Mapped[int] = mapped_column(Integer, default=0)
    impact_summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class IncidentCluster(Base):
    """Clustered set of correlated anomalies into an incident."""
    __tablename__ = "incident_clusters"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    incidents_count: Mapped[int] = mapped_column(Integer, default=1)
    anomalies_count: Mapped[int] = mapped_column(Integer, default=1)
    fingerprint: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class IncidentTimeline(Base):
    """Timeline entry in an incident investigation."""
    __tablename__ = "incident_timeline"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id: Mapped[str] = mapped_column(String(64), ForeignKey("incidents.id"), index=True, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(64), default="system")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class IncidentEvidence(Base):
    """Evidence item supporting an incident hypothesis."""
    __tablename__ = "incident_evidence"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id: Mapped[str] = mapped_column(String(64), ForeignKey("incidents.id"), index=True, nullable=False)
    evidence_type: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    source: Mapped[str] = mapped_column(String(64), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SLODefinition(Base):
    """Service Level Objective definition."""
    __tablename__ = "slo_definitions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    metric_type: Mapped[SLOMetricType] = mapped_column(Enum(SLOMetricType), nullable=False)
    target_pct: Mapped[float] = mapped_column(Float, nullable=False, default=99.9)
    window: Mapped[str] = mapped_column(String(32), nullable=False, default="30d")
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SLOBreach(Base):
    """SLO Breach record."""
    __tablename__ = "slo_breaches"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    slo_id: Mapped[str] = mapped_column(String(64), ForeignKey("slo_definitions.id"), index=True, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    observed_value: Mapped[float] = mapped_column(Float, nullable=False)
    target_value: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(32), default="HIGH")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ErrorBudget(Base):
    """Error Budget consumption tracking."""
    __tablename__ = "error_budgets"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    slo_id: Mapped[str] = mapped_column(String(64), ForeignKey("slo_definitions.id"), index=True, nullable=False)
    allowed_failure_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.1)
    consumed_failure_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.02)
    remaining_budget_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.08)
    policy: Mapped[SLOPolicy] = mapped_column(Enum(SLOPolicy), nullable=False, default=SLOPolicy.WARN)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PerformanceRegression(Base):
    """Pre vs Post release performance regression record."""
    __tablename__ = "performance_regressions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    release_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    metric_name: Mapped[str] = mapped_column(String(128), nullable=False)
    baseline_value: Mapped[float] = mapped_column(Float, nullable=False)
    current_value: Mapped[float] = mapped_column(Float, nullable=False)
    delta_pct: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.9)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SecurityIncident(Base):
    """Runtime security event or incident."""
    __tablename__ = "security_incidents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    service: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    environment: Mapped[str] = mapped_column(String(64), nullable=False, default="production")
    event_type: Mapped[str] = mapped_column(String(128), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), default="HIGH")
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class MitigationRecommendation(Base):
    """Mitigation recommendation for an incident."""
    __tablename__ = "mitigation_recommendations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id: Mapped[str] = mapped_column(String(64), ForeignKey("incidents.id"), index=True, nullable=False)
    recommendation_type: Mapped[MitigationType] = mapped_column(Enum(MitigationType), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(32), default="LOW")
    requires_approval: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PostIncidentReview(Base):
    """Post-incident review (Postmortem) with 5-Whys and prevention loop."""
    __tablename__ = "post_incident_reviews"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_id: Mapped[str] = mapped_column(String(64), ForeignKey("incidents.id"), index=True, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    impact: Mapped[str] = mapped_column(Text, nullable=False)
    timeline: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    primary_root_cause: Mapped[str] = mapped_column(Text, nullable=False)
    contributing_factors: Mapped[list[str]] = mapped_column(JSON, default=list)
    five_whys: Mapped[list[str]] = mapped_column(JSON, default=list)
    preventative_actions: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RuntimeAuditEvent(Base):
    """Audit log for runtime events and incident mitigation responses."""
    __tablename__ = "runtime_audit_events"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    actor: Mapped[str] = mapped_column(String(128), nullable=False)
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
