"""
Test Collector service for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

from typing import Any

from app.reports.engine.definitions import TestSummary


class TestCollector:
    """Collects and aggregates test results, suites, and coverage metrics for phase reports."""

    @classmethod
    def create_summary(
        cls,
        total: int,
        passed: int,
        failed: int = 0,
        skipped: int = 0,
        errored: int = 0,
        coverage_pct: float | None = None,
        test_suites: list[dict[str, Any]] | None = None,
        last_exec: str = "2026-09-05 12:00:00 UTC",
    ) -> TestSummary:
        pass_rate = round((passed / total * 100.0), 1) if total > 0 else 100.0
        cov_avail = coverage_pct is not None
        return TestSummary(
            total_tests=total,
            passed=passed,
            failed=failed,
            skipped=skipped,
            errored=errored,
            pass_rate=pass_rate,
            coverage_statements=coverage_pct if cov_avail else None,
            coverage_lines=coverage_pct if cov_avail else None,
            coverage_available=cov_avail,
            coverage_notes="Instrumented via pytest & runtime coverage engine" if cov_avail else "Coverage instrumentation not configured",
            last_execution=last_exec,
            test_suites=test_suites or [],
        )
