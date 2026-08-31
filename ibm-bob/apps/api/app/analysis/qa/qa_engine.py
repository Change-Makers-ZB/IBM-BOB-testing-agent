"""
Master QA Intelligence Engine Orchestrator for Phase 10 QAI.

Coordinates Requirements -> Test Discovery -> Boundary Analysis -> Error Paths ->
Test Gap Detection -> Risk Scoring -> Coverage Estimation -> Regression Impact.
"""

from __future__ import annotations

import time
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.qa.boundary_analysis import BoundaryAnalysisEngine
from app.analysis.qa.coverage_engine import CoverageEngine
from app.analysis.qa.decision_table import DecisionTableEngine
from app.analysis.qa.error_path_analysis import ErrorPathAnalyzer
from app.analysis.qa.regression_engine import RegressionEngine
from app.analysis.qa.requirement_engine import RequirementEngine
from app.analysis.qa.risk_scoring import QARiskScoringEngine
from app.analysis.qa.test_discovery import TestDiscoveryEngine
from app.analysis.qa.test_gap_detector import TestGapDetector
from app.repositories.qa_repository import QARepository

log = structlog.get_logger(__name__)


class QAIntelligenceEngine:
    """Master pipeline stage orchestrator for Phase 10 QA Intelligence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.req_engine = RequirementEngine(session)
        self.test_discovery = TestDiscoveryEngine(session)
        self.boundary_engine = BoundaryAnalysisEngine(session)
        self.decision_table_engine = DecisionTableEngine()
        self.error_path_analyzer = ErrorPathAnalyzer(session)
        self.gap_detector = TestGapDetector(session)
        self.risk_engine = QARiskScoringEngine(session)
        self.coverage_engine = CoverageEngine(session)
        self.regression_engine = RegressionEngine(session)
        self.repository = QARepository(session)

    async def run_qa_analysis(self, scan_id: str) -> dict[str, Any]:
        t0 = time.perf_counter()
        log.info("qa_analysis_started", scan_id=scan_id)

        # 1. Requirement Intelligence & Traceability
        requirements, req_traces = await self.req_engine.extract_and_map_requirements(scan_id)
        log.info("requirements_analyzed", scan_id=scan_id, count=len(requirements))

        # 2. Test Discovery
        discovered_tests, coverage_mappings = await self.test_discovery.discover_tests(scan_id)
        log.info("tests_discovered", scan_id=scan_id, count=len(discovered_tests))

        # 3. Boundary & Error Path Analysis
        boundaries = await self.boundary_engine.analyze_boundaries(scan_id)
        error_gaps, qa_findings = await self.error_path_analyzer.analyze_error_paths(scan_id)

        # 4. Test Gap Detection
        test_gaps = await self.gap_detector.detect_test_gaps(scan_id, requirements, discovered_tests)
        all_gaps = test_gaps + error_gaps
        log.info("test_gaps_detected", scan_id=scan_id, count=len(all_gaps))

        # 5. Risk Scoring & Coverage Estimation
        risk_scores = await self.risk_engine.compute_risk_scores(scan_id, all_gaps)
        coverage_summary = await self.coverage_engine.compute_coverage(scan_id, requirements, discovered_tests, coverage_mappings)

        # 6. Regression Impact Analysis
        regression_candidates = await self.regression_engine.analyze_regression_impact(scan_id, discovered_tests)

        # 7. Persist Results via Repository
        await self.repository.save_qa_analysis(
            scan_id=scan_id,
            requirements=requirements,
            traces=req_traces,
            tests=discovered_tests,
            mappings=coverage_mappings,
            boundaries=boundaries,
            gaps=all_gaps,
            findings=qa_findings,
            risk_scores=risk_scores,
            regression_impacts=regression_candidates,
        )

        t_total = (time.perf_counter() - t0) * 1000.0
        log.info("qa_analysis_completed", scan_id=scan_id, duration_ms=t_total)

        return {
            "scan_id": scan_id,
            "duration_ms": t_total,
            "total_requirements": len(requirements),
            "total_tests": len(discovered_tests),
            "total_gaps": len(all_gaps),
            "total_risk_scores": len(risk_scores),
            "total_findings": len(qa_findings),
            "total_regression_candidates": len(regression_candidates),
            "requirement_coverage_pct": coverage_summary.requirement_coverage_pct,
            "branch_coverage_estimate_pct": coverage_summary.branch_coverage_estimate_pct,
            "logic_coverage_pct": coverage_summary.logic_coverage_pct,
            "coverage_type": coverage_summary.coverage_type,
        }
