# Phase 10: QA Intelligence & Intelligent Test Analysis Engine (QAI) Architecture

## Overview
Phase 10 introduces **QAI (QA Intelligence Engine)** to the IBM BOB platform. Positioned strictly downstream of static analysis (Phases 1-8) and AI Reasoning (Phase 9), QAI converts codebase facts, execution paths, logic findings, requirements, and existing test suites into evidence-based QA risk scores, requirement-to-code traceability links, boundary test conditions, test gaps, decision tables, regression candidate suites, and AI-generated draft test scenarios.

## Core Architecture & Pipelines

```
Source Code + Requirements + Existing Tests + Logic Findings (Phase 8) + UCKG (Phase 7)
                                  │
                                  ▼
Requirement Intelligence ────► Extract & Map Requirements (EXACT, STRONG, PROBABLE)
                                  │
Test Discovery Engine ────────► Discover Existing Unit/Integration Tests & Coverage Mappings
                                  │
Boundary & Error Analysis ───► Extract Boundary Values & Untested Exception Paths
                                  │
Test Gap Detector ───────────► Identify 11 Test Gap Categories with Citations
                                  │
Risk Scoring Engine ─────────► Evaluate 14 Weighted QA Risk Factors (CRITICAL, HIGH, MEDIUM)
                                  │
Coverage Estimator ──────────► Calculate Static Coverage Estimates (STATIC_COVERAGE_ESTIMATE)
                                  │
Regression Engine ───────────► Change-to-Test Mapping & Prioritization (P0, P1, P2, P3)
                                  │
AI QA Scenario Generator ────► Generate Draft Scenarios via Phase 9 ACRE (Status: DRAFT)
```

## Key Components

- `app/models/qa_intelligence.py`: 20 ORM models storing requirements, traces, test cases, test suites, test steps, test scenarios, oracles, boundary conditions, risk scores, coverage mappings, test gaps, qa findings, and regression impact records.
- `app/analysis/qa/requirement_engine.py`: Requirement cataloging & traceability mapping.
- `app/analysis/qa/test_discovery.py`: Multi-framework test discovery (pytest, Jest, JUnit, Go testing, etc.).
- `app/analysis/qa/boundary_analysis.py`: Condition boundary analysis.
- `app/analysis/qa/decision_table.py`: Pairwise decision table generator.
- `app/analysis/qa/error_path_analysis.py`: Exception path & rollback branch analyzer.
- `app/analysis/qa/risk_scoring.py`: 14-factor weighted risk scoring.
- `app/analysis/qa/coverage_engine.py`: Multi-dimensional static coverage estimator.
- `app/analysis/qa/test_gap_detector.py`: 11-category test gap detector.
- `app/analysis/qa/regression_engine.py`: Prioritized regression candidate selector (`P0`-`P3`).
- `app/analysis/qa/ai_qa_generator.py`: Evidence-grounded draft test scenario generator using Phase 9 ACRE.
- `app/analysis/qa/qa_engine.py`: Master `QAIntelligenceEngine` orchestrator.
- `app/repositories/qa_repository.py`: Async persistence repository.
- `app/api/v1/qa.py`: FastAPI router (`/api/v1/scans/{scan_id}/qa/*`).
- `apps/web/app/(shell)/scans/[scanId]/QADashboardPanel.tsx`: Next.js 14 QA Dashboard workspace.
