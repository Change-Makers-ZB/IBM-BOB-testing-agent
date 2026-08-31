# Phase 11: Intelligent Test Engine (ITE) Architecture

## Overview
Phase 11 introduces **ITE (Intelligent Test Engine)** to the IBM BOB platform. Positioned strictly downstream of Phase 10 (QA Intelligence), Phase 11 converts Phase 10 QA risk scores, requirements, test gaps, and boundary conditions into structured test designs, synthetic test data, verifiable test oracles, executable code artifacts, static code validation, security guardrails, smell analysis, and human review workflows. Executable test execution belongs downstream in Phase 12.

## Core Pipeline Flow

```
Phase 10 QA Intelligence (Requirements + Test Gaps + Risk + Boundary Conditions)
                                   │
                                   ▼
Test Design Engine ──────────────► Generate Test Design (Objective, Input Classes, Preconditions, AAA Path)
                                   │
Test Data Engine ────────────────► Derive Synthetic Test Data & Equivalence Partitions
                                   │
Oracle Engine ───────────────────► Derive Verifiable Oracles (Return Value, Exception, API, State)
                                   │
Negative Test Engine ────────────► Generate Negative & Boundary Test Scenarios
                                   │
Test Code Generator ─────────────► Generate Formatted Code Artifacts (pytest, Jest, JUnit, Go testing)
                                   │
Test Code Validator & Security ──► AST Syntax Check, Symbol Resolution & Security Guardrails (rm -rf, secrets)
                                   │
Test Smell Analyzer ─────────────► Detect Quality Smells (Weak Assertions, Over-Mocking, Missing Assertions)
                                   │
Test Staleness Detector ─────────► Evidence Provenance Fingerprinting (CURRENT / STALE)
                                   │
Human Review Workflow ───────────► Status: DRAFT -> REVIEW_REQUIRED -> APPROVED / REJECTED -> READY
```

## Key Components

- `app/models/test_engine.py`: 16 ORM models for test artifacts, designs, data records, oracles, code artifacts, API artifacts, mocks, smells, reviews, staleness records, and metrics.
- `app/analysis/test_engine/test_design_engine.py`: Multi-dimensional test design strategy selector.
- `app/analysis/test_engine/test_data_engine.py`: Constraint-derived synthetic test data generator.
- `app/analysis/test_engine/oracle_engine.py`: Verifiable oracle assertion engine.
- `app/analysis/test_engine/negative_test_engine.py`: Invalid input & exception path scenario generator.
- `app/analysis/test_engine/test_code_generator.py`: Project-convention code generator (AAA pattern).
- `app/analysis/test_engine/test_code_validator.py`: Static AST syntax validation & security guardrails.
- `app/analysis/test_engine/test_smell_analyzer.py`: Static smell analyzer (`WEAK_ASSERTION`, `OVER_MOCKING`).
- `app/analysis/test_engine/test_staleness_detector.py`: Provenance fingerprint staleness detector.
- `app/analysis/test_engine/test_engine.py`: Master `MasterTestEngine` orchestrator.
- `app/repositories/test_engine_repository.py`: Async persistence repository.
- `app/api/v1/test_engine.py`: FastAPI router (`/api/v1/tests/*`).
- `apps/web/app/(shell)/scans/[scanId]/TestEngineDashboardPanel.tsx`: Next.js 14 Test Engine Workspace.
