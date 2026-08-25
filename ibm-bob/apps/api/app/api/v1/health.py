"""
Health check endpoints.

GET /health  — basic liveness check
GET /ready   — readiness check (verifies DB connectivity)
"""

from __future__ import annotations

import structlog
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.config.settings import get_settings
from app.schemas.common import HealthResponse, ReadyResponse

log = structlog.get_logger(__name__)
router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness check",
    description="Returns 200 if the API process is running.",
)
async def health_check() -> HealthResponse:
    """Liveness probe — always returns 200 if the process is alive."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        version="0.1.0",
        environment=settings.APP_ENV,
    )


@router.get(
    "/ready",
    summary="Readiness check",
    description="Returns 200 if the API is ready to serve traffic (database reachable).",
)
async def readiness_check(db: AsyncSession = Depends(get_db)) -> JSONResponse:
    """Readiness probe — checks database connectivity."""
    checks: dict[str, str] = {}

    # Database check
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as exc:
        log.error("readiness_database_check_failed", error=str(exc))
        checks["database"] = "error"

    overall = "ok" if all(v == "ok" for v in checks.values()) else "degraded"
    status_code = status.HTTP_200_OK if overall == "ok" else status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=status_code,
        content=ReadyResponse(
            status=overall,
            database=checks.get("database", "unknown"),
            checks=checks,
        ).model_dump(),
    )
