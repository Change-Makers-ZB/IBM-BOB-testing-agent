"""
Telemetry Ingestion Engine for Phase 17: Ingestion, Secret/PII Redaction & Normalization.
"""

from __future__ import annotations

import re
import hashlib
from datetime import datetime
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.runtime_engine import (
    LogLevel,
    RuntimeEventRecord,
    RuntimeEventType,
    RuntimeLog,
    RuntimeMetric,
    RuntimeSpan,
    RuntimeTrace,
    TelemetryEvent,
    TelemetryType,
)
from app.repositories.runtime_repository import RuntimeRepository


# Patterns for secret/PII redaction
SECRET_PATTERNS = [
    (re.compile(r'(?i)(bearer\s+)[A-Za-z0-9\-\._~\+\/]+=*'), r'\1[REDACTED]'),
    (re.compile(r'(?i)(password\s*[:=]\s*)[^\s,;&]+'), r'\1[REDACTED]'),
    (re.compile(r'(?i)(api[_-]?key\s*[:=]\s*)[^\s,;&]+'), r'\1[REDACTED]'),
    (re.compile(r'(?i)(secret\s*[:=]\s*)[^\s,;&]+'), r'\1[REDACTED]'),
    (re.compile(r'(?i)(authorization\s*[:=]\s*)[^\s,;&]+'), r'\1[REDACTED]'),
    (re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'), r'[ANONYMIZED_EMAIL]'),
]


class TelemetryIngestionEngine:
    """Ingests raw telemetry, enforces secret/PII redaction, and normalizes into common schemas."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = RuntimeRepository(session)

    def redact_secrets(self, text: str) -> str:
        """Redact tokens, passwords, API keys, emails, and sensitive headers."""
        if not text:
            return ""
        sanitized = text
        for pattern, replacement in SECRET_PATTERNS:
            sanitized = pattern.sub(replacement, sanitized)
        return sanitized

    def generate_fingerprint(self, service: str, message_or_name: str) -> str:
        """Generate deduplication fingerprint based on normalized error/metric content."""
        clean = re.sub(r'\d+', 'N', message_or_name[:200])
        return hashlib.sha256(f"{service}:{clean}".encode()).hexdigest()[:32]

    async def ingest_log(
        self,
        *,
        service: str,
        environment: str = "production",
        level: str = "INFO",
        message: str,
        trace_id: str | None = None,
        request_id: str | None = None,
        deployment_id: str | None = None,
        release_id: str | None = None,
        source: str = "app",
    ) -> RuntimeLog:
        redacted_msg = self.redact_secrets(message)
        norm_level = LogLevel[level.upper()] if level.upper() in LogLevel.__members__ else LogLevel.INFO
        fingerprint = self.generate_fingerprint(service, redacted_msg)

        log = RuntimeLog(
            service=service,
            environment=environment,
            timestamp=datetime.utcnow(),
            level=norm_level,
            message=redacted_msg,
            normalized_message=redacted_msg[:500],
            trace_id=trace_id,
            request_id=request_id,
            deployment_id=deployment_id,
            release_id=release_id,
            source=source,
            fingerprint=fingerprint,
        )

        # Envelop as TelemetryEvent
        telemetry = TelemetryEvent(
            project_id="proj-default",
            environment=environment,
            service=service,
            telemetry_type=TelemetryType.LOGS,
            trace_id=trace_id,
            request_id=request_id,
            deployment_id=deployment_id,
            release_id=release_id,
            severity=norm_level.value,
            source=source,
            fingerprint=fingerprint,
            payload={"message": redacted_msg},
        )
        await self.repo.save_telemetry_event(telemetry)
        return await self.repo.save_runtime_log(log)

    async def ingest_metric(
        self,
        *,
        name: str,
        service: str,
        environment: str = "production",
        value: float,
        unit: str = "count",
        labels: dict[str, Any] | None = None,
        source: str = "prometheus",
    ) -> RuntimeMetric:
        # High cardinality sanitization for labels
        sanitized_labels = {}
        if labels:
            for k, v in list(labels.items())[:10]:
                sanitized_labels[str(k)[:64]] = self.redact_secrets(str(v)[:128])

        metric = RuntimeMetric(
            name=name,
            service=service,
            environment=environment,
            timestamp=datetime.utcnow(),
            value=value,
            unit=unit,
            labels=sanitized_labels,
            source=source,
        )
        return await self.repo.save_runtime_metric(metric)

    async def ingest_trace(
        self,
        *,
        trace_id: str,
        service: str,
        operation: str,
        duration_ms: float,
        status: str = "OK",
        spans: list[dict[str, Any]] | None = None,
        deployment_id: str | None = None,
        release_id: str | None = None,
    ) -> RuntimeTrace:
        span_records = []
        if spans:
            for s in spans:
                span_records.append(
                    RuntimeSpan(
                        id=s.get("span_id", str(uuid.uuid4())),
                        trace_id=trace_id,
                        parent_span_id=s.get("parent_span_id"),
                        service=s.get("service", service),
                        operation=s.get("operation", operation),
                        duration_ms=float(s.get("duration_ms", 0.0)),
                        status=s.get("status", status),
                        attributes=s.get("attributes", {}),
                    )
                )
        else:
            span_records.append(
                RuntimeSpan(
                    id=str(uuid.uuid4()),
                    trace_id=trace_id,
                    service=service,
                    operation=operation,
                    duration_ms=duration_ms,
                    status=status,
                )
            )

        trace = RuntimeTrace(
            id=trace_id,
            service=service,
            operation=operation,
            duration_ms=duration_ms,
            status=status,
            spans_count=len(span_records),
            deployment_id=deployment_id,
            release_id=release_id,
        )
        return await self.repo.save_runtime_trace(trace, span_records)
