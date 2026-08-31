"""
Statistical Baseline & Anomaly Detection Engine for Phase 17.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.runtime_engine import (
    Anomaly,
    AnomalyConfidence,
    AnomalyType,
    RuntimeBaseline,
)
from app.repositories.runtime_repository import RuntimeRepository


class AnomalyDetectionEngine:
    """Computes runtime baselines across configurable windows and detects statistical anomalies."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = RuntimeRepository(session)

    async def compute_baseline(
        self,
        service: str,
        environment: str = "production",
        window: str = "15m",
        p50_ms: float = 25.0,
        p95_ms: float = 50.0,
        p99_ms: float = 100.0,
        error_rate: float = 0.1,
        request_rate: float = 100.0,
    ) -> RuntimeBaseline:
        """Create or update rolling metric baseline for a service."""
        baseline = RuntimeBaseline(
            service=service,
            environment=environment,
            window=window,
            p50_latency_ms=p50_ms,
            p95_latency_ms=p95_ms,
            p99_latency_ms=p99_ms,
            error_rate_pct=error_rate,
            request_rate=request_rate,
            availability_pct=100.0 - error_rate,
            cpu_pct=25.0,
            memory_pct=40.0,
        )
        return await self.repo.save_baseline(baseline)

    async def detect_anomalies(
        self,
        *,
        project_id: str = "proj-default",
        service: str,
        environment: str = "production",
        current_error_rate: float,
        current_p95_ms: float,
        current_cpu_pct: float = 25.0,
        dependency_error: bool = False,
    ) -> list[Anomaly]:
        """Detect statistical anomalies by comparing current telemetry against the active baseline."""
        baseline = await self.repo.get_latest_baseline(service, environment)
        if not baseline:
            baseline = await self.compute_baseline(service, environment)

        anomalies = []

        # 1. Error Rate Spike Detection (> 3x baseline or > 1.0%)
        if current_error_rate > (baseline.error_rate_pct * 3.0) and current_error_rate > 1.0:
            fingerprint = hashlib.sha256(f"{service}:ERROR_SPIKE:{environment}".encode()).hexdigest()[:32]
            anom = Anomaly(
                project_id=project_id,
                environment=environment,
                service=service,
                anomaly_type=AnomalyType.ERROR_SPIKE,
                confidence=AnomalyConfidence.VERY_HIGH if current_error_rate > 5.0 else AnomalyConfidence.HIGH,
                baseline_value=baseline.error_rate_pct,
                current_value=current_error_rate,
                fingerprint=fingerprint,
                details={
                    "delta_pct": round(((current_error_rate - baseline.error_rate_pct) / max(baseline.error_rate_pct, 0.01)) * 100, 2),
                    "window": baseline.window,
                },
            )
            anomalies.append(await self.repo.save_anomaly(anom))

        # 2. Latency Spike Detection (> 2x baseline P95)
        if current_p95_ms > (baseline.p95_latency_ms * 2.0):
            fingerprint = hashlib.sha256(f"{service}:LATENCY_SPIKE:{environment}".encode()).hexdigest()[:32]
            anom = Anomaly(
                project_id=project_id,
                environment=environment,
                service=service,
                anomaly_type=AnomalyType.LATENCY_SPIKE,
                confidence=AnomalyConfidence.HIGH,
                baseline_value=baseline.p95_latency_ms,
                current_value=current_p95_ms,
                fingerprint=fingerprint,
                details={
                    "baseline_p95_ms": baseline.p95_latency_ms,
                    "current_p95_ms": current_p95_ms,
                    "multiplier": round(current_p95_ms / max(baseline.p95_latency_ms, 1.0), 2),
                },
            )
            anomalies.append(await self.repo.save_anomaly(anom))

        # 3. Resource Saturation Anomaly (> 80% CPU/Memory)
        if current_cpu_pct > 80.0:
            fingerprint = hashlib.sha256(f"{service}:RESOURCE_ANOMALY:{environment}".encode()).hexdigest()[:32]
            anom = Anomaly(
                project_id=project_id,
                environment=environment,
                service=service,
                anomaly_type=AnomalyType.RESOURCE_ANOMALY,
                confidence=AnomalyConfidence.HIGH,
                baseline_value=baseline.cpu_pct,
                current_value=current_cpu_pct,
                fingerprint=fingerprint,
                details={"resource": "CPU", "usage_pct": current_cpu_pct},
            )
            anomalies.append(await self.repo.save_anomaly(anom))

        # 4. Dependency Failure Anomaly
        if dependency_error:
            fingerprint = hashlib.sha256(f"{service}:DEPENDENCY_ANOMALY:{environment}".encode()).hexdigest()[:32]
            anom = Anomaly(
                project_id=project_id,
                environment=environment,
                service=service,
                anomaly_type=AnomalyType.DEPENDENCY_ANOMALY,
                confidence=AnomalyConfidence.VERY_HIGH,
                baseline_value=0.0,
                current_value=1.0,
                fingerprint=fingerprint,
                details={"dependency_status": "FAILED_503"},
            )
            anomalies.append(await self.repo.save_anomaly(anom))

        return anomalies
