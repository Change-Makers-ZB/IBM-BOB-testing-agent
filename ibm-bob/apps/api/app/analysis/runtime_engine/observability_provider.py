"""
Multi-provider Observability Abstraction for OpenTelemetry, Prometheus, Logs, Webhooks.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.runtime_engine.telemetry_ingestion_engine import TelemetryIngestionEngine


class BaseObservabilityProvider:
    """Abstract base provider interface for runtime observability tools."""

    def __init__(self, session: AsyncSession) -> None:
        self.ingestion = TelemetryIngestionEngine(session)

    async def ingest_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError


class OpenTelemetryProvider(BaseObservabilityProvider):
    """OpenTelemetry OTLP JSON trace/metric/log provider."""

    async def ingest_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        service = payload.get("service_name", "unknown-service")
        environment = payload.get("environment", "production")
        logs_count, traces_count, metrics_count = 0, 0, 0

        # Ingest logs
        for log_data in payload.get("resource_logs", []):
            msg = log_data.get("body", "")
            level = log_data.get("severity_text", "INFO")
            await self.ingestion.ingest_log(
                service=service,
                environment=environment,
                level=level,
                message=msg,
                trace_id=log_data.get("trace_id"),
                source="opentelemetry",
            )
            logs_count += 1

        # Ingest traces
        for trace_data in payload.get("resource_spans", []):
            await self.ingestion.ingest_trace(
                trace_id=trace_data.get("trace_id", "t-gen"),
                service=service,
                operation=trace_data.get("operation_name", "HTTP GET"),
                duration_ms=float(trace_data.get("duration_ms", 12.5)),
                status=trace_data.get("status", "OK"),
                spans=trace_data.get("spans", []),
                release_id=trace_data.get("release_id"),
            )
            traces_count += 1

        # Ingest metrics
        for metric_data in payload.get("resource_metrics", []):
            await self.ingestion.ingest_metric(
                name=metric_data.get("name", "http_requests_total"),
                service=service,
                environment=environment,
                value=float(metric_data.get("value", 1.0)),
                unit=metric_data.get("unit", "count"),
                labels=metric_data.get("labels", {}),
                source="opentelemetry",
            )
            metrics_count += 1

        return {
            "provider": "OpenTelemetryProvider",
            "status": "ACCEPTED",
            "logs_ingested": logs_count,
            "traces_ingested": traces_count,
            "metrics_ingested": metrics_count,
        }


class PrometheusProvider(BaseObservabilityProvider):
    """Prometheus metrics pushgateway provider."""

    async def ingest_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        metrics = payload.get("metrics", [])
        ingested = 0
        for m in metrics:
            await self.ingestion.ingest_metric(
                name=m.get("name", "metric"),
                service=m.get("service", "prometheus-service"),
                environment=m.get("environment", "production"),
                value=float(m.get("value", 0.0)),
                unit=m.get("unit", "count"),
                labels=m.get("labels", {}),
                source="prometheus",
            )
            ingested += 1
        return {"provider": "PrometheusProvider", "status": "ACCEPTED", "metrics_ingested": ingested}


class StructuredLogProvider(BaseObservabilityProvider):
    """JSON structured log provider."""

    async def ingest_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        logs = payload.get("logs", [])
        ingested = 0
        for l in logs:
            await self.ingestion.ingest_log(
                service=l.get("service", "app"),
                environment=l.get("environment", "production"),
                level=l.get("level", "INFO"),
                message=l.get("message", ""),
                trace_id=l.get("trace_id"),
                request_id=l.get("request_id"),
                source="json_logger",
            )
            ingested += 1
        return {"provider": "StructuredLogProvider", "status": "ACCEPTED", "logs_ingested": ingested}
