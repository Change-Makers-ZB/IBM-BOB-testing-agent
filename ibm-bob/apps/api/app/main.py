"""
IBM BOB API — Application Entry Point.

FastAPI application factory with middleware, exception handlers,
and router registration.
"""

from __future__ import annotations

import time
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import sqlalchemy as sa
import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import (
    ai,
    ast,
    call_graph,
    control_flow,
    data_flow,
    defects,
    execution,
    health,
    knowledge_graph,
    logic,
    modules,
    phase_reports,
    predictions,
    projects,
    qa,
    quality,
    releases,
    repairs,
    reports,
    repositories,
    runtime,
    scans,
    symbols,
    test_engine,
)
from app.common.exceptions import (
    IngestionError,
    InvalidRepositoryError,
    ProjectNotFoundError,
    RepositoryNotFoundError,
    RepositoryTooLargeError,
    ScanNotFoundError,
    UnsupportedRepositoryError,
)
from app.config.database import Base, engine
from app.config.logging import configure_logging
from app.config.settings import get_settings

log = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan — startup and shutdown logic."""
    settings = get_settings()
    configure_logging(settings.APP_LOG_LEVEL)

    log.info(
        "ibm_bob_api_starting",
        environment=settings.APP_ENV,
        debug=settings.APP_DEBUG,
        version="0.1.0",
        database=settings.DATABASE_URL.split("@")[-1] if "@" in settings.DATABASE_URL else settings.DATABASE_URL,
    )

    # Auto-create tables for SQLite (no Alembic needed in dev mode)
    if settings.DATABASE_URL.startswith("sqlite"):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            # Enable WAL mode for better concurrency between background tasks and requests
            await conn.execute(sa.text("PRAGMA journal_mode=WAL"))
            await conn.execute(sa.text("PRAGMA synchronous=NORMAL"))
        log.info("sqlite_tables_created", message="All SQLite tables auto-created")

    yield

    log.info("ibm_bob_api_shutdown")
    await engine.dispose()


def create_application() -> FastAPI:
    """Factory function that creates and configures the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="IBM BOB — AI Software Logic Intelligence Engine",
        description=(
            "Production-grade AI-powered Software Logic Intelligence and QA Analysis Platform. "
            "Phase 1: Repository Ingestion Pipeline."
        ),
        version="0.1.0",
        docs_url="/api/docs" if settings.APP_DEBUG else None,
        redoc_url="/api/redoc" if settings.APP_DEBUG else None,
        openapi_url="/api/openapi.json" if settings.APP_DEBUG else None,
        lifespan=lifespan,
    )

    # -------------------------------------------------------------------------
    # Middleware
    # -------------------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_timing_middleware(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        return response

    # -------------------------------------------------------------------------
    # Exception Handlers
    # -------------------------------------------------------------------------
    @app.exception_handler(ProjectNotFoundError)
    async def project_not_found_handler(request: Request, exc: ProjectNotFoundError):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "project_not_found", "message": str(exc)},
        )

    @app.exception_handler(RepositoryNotFoundError)
    async def repository_not_found_handler(request: Request, exc: RepositoryNotFoundError):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "repository_not_found", "message": str(exc)},
        )

    @app.exception_handler(ScanNotFoundError)
    async def scan_not_found_handler(request: Request, exc: ScanNotFoundError):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "scan_not_found", "message": str(exc)},
        )

    @app.exception_handler(InvalidRepositoryError)
    async def invalid_repository_handler(request: Request, exc: InvalidRepositoryError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"error": "invalid_repository", "message": str(exc)},
        )

    @app.exception_handler(RepositoryTooLargeError)
    async def repository_too_large_handler(request: Request, exc: RepositoryTooLargeError):
        return JSONResponse(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            content={"error": "repository_too_large", "message": str(exc)},
        )

    @app.exception_handler(UnsupportedRepositoryError)
    async def unsupported_repository_handler(request: Request, exc: UnsupportedRepositoryError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "unsupported_repository", "message": str(exc)},
        )

    @app.exception_handler(IngestionError)
    async def ingestion_error_handler(request: Request, exc: IngestionError):
        log.error("ingestion_error", error=str(exc))
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "ingestion_error", "message": "Repository ingestion failed."},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        log.error("unhandled_exception", error=str(exc), path=request.url.path, exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "internal_server_error", "message": "An unexpected error occurred."},
        )

    # -------------------------------------------------------------------------
    # Routers
    # -------------------------------------------------------------------------
    app.include_router(health.router, tags=["Health"])
    app.include_router(projects.router, prefix="/api/v1", tags=["Projects"])
    app.include_router(repositories.router, prefix="/api/v1", tags=["Repositories"])
    app.include_router(scans.router, prefix="/api/v1", tags=["Scans"])
    app.include_router(ast.router, prefix="/api/v1", tags=["AST"])
    app.include_router(symbols.router, prefix="/api/v1", tags=["Symbols"])
    app.include_router(symbols.scans_router, prefix="/api/v1", tags=["Symbols"])
    app.include_router(modules.router, prefix="/api/v1", tags=["Modules"])
    app.include_router(call_graph.router, prefix="/api/v1", tags=["Call Graph"])
    app.include_router(call_graph.scans_router, prefix="/api/v1", tags=["Call Graph"])
    app.include_router(call_graph.symbols_router, prefix="/api/v1", tags=["Call Graph"])
    app.include_router(control_flow.router, prefix="/api/v1", tags=["Control Flow"])
    app.include_router(control_flow.scans_router, prefix="/api/v1", tags=["Control Flow"])
    app.include_router(control_flow.symbols_router, prefix="/api/v1", tags=["Control Flow"])
    app.include_router(data_flow.router, prefix="/api/v1", tags=["Data Flow"])
    app.include_router(data_flow.scans_router, prefix="/api/v1", tags=["Data Flow"])
    app.include_router(data_flow.symbols_router, prefix="/api/v1", tags=["Data Flow"])
    app.include_router(data_flow.functions_router, prefix="/api/v1", tags=["Data Flow"])
    app.include_router(data_flow.cfgs_router, prefix="/api/v1", tags=["Data Flow"])
    app.include_router(knowledge_graph.router, prefix="/api/v1", tags=["Knowledge Graph"])
    app.include_router(knowledge_graph.scans_router, prefix="/api/v1", tags=["Knowledge Graph"])
    app.include_router(logic.router, prefix="/api/v1", tags=["Logic Intelligence"])
    app.include_router(ai.router, prefix="/api/v1", tags=["AI Code Reasoning Engine"])
    app.include_router(qa.router, prefix="/api/v1", tags=["QA Intelligence Engine"])
    app.include_router(test_engine.router, prefix="/api/v1", tags=["Intelligent Test Engine"])
    app.include_router(execution.router, prefix="/api/v1", tags=["Secure Test Execution Engine"])
    app.include_router(defects.router, prefix="/api/v1", tags=["Defect Intelligence Engine"])
    app.include_router(repairs.router, prefix="/api/v1", tags=["Intelligent Code Repair Engine"])
    app.include_router(quality.router, prefix="/api/v1", tags=["Continuous Quality Intelligence Engine"])
    app.include_router(releases.router, prefix="/api/v1", tags=["Release Intelligence Engine"])
    app.include_router(runtime.router, prefix="/api/v1", tags=["Runtime Intelligence Engine"])
    app.include_router(predictions.router, prefix="/api/v1", tags=["Predictive Quality Engine"])
    app.include_router(phase_reports.router, prefix="/api/v1", tags=["Phase Reports"])
    app.include_router(reports.router, prefix="/api/v1", tags=["Reports"])



    return app


app = create_application()
