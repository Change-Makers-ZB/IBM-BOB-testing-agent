# ADR-010: Evidence-Based QA Intelligence Architecture

## Status
Approved

## Context
Phase 10 requires an intelligent QA analysis system capable of understanding software structure, logic, execution paths, dependencies, requirements, and test suites, converting these static facts into risk scores, requirement traceability, test gaps, decision tables, boundary scenarios, and regression impact priorities.

## Decision Drivers
1. **Evidence-Based Principle**: AI must never invent business requirements (e.g., guessing limits like `max_amount = 100000`) or claim features are fully tested without static evidence.
2. **Static vs. Runtime Distinction**: Inferred coverage metrics must be explicitly labeled `STATIC_COVERAGE_ESTIMATE` to distinguish them from actual runtime execution (`ACTUAL_RUNTIME_COVERAGE`).
3. **Draft-Only AI Test Generation**: AI-generated test scenarios are saved with status `DRAFT` and `REVIEW_REQUIRED`. BOB does not automatically execute tests against production environments.
4. **No Infrastructure Duplication**: Leverages existing Phases 1-9 without reimplementing AST, symbols, call graphs, CFGs, data flows, UCKG, or ACRE reasoning.

## Decision
We implement Phase 10 as an async pipeline stage (`QAIntelligenceEngine`) integrated into the FastAPI backend and Next.js 14 frontend dashboard.

- Requirements are extracted from docs, OpenAPI specs, docstrings, and user inputs, mapped to symbols/files with confidence ratings (`EXACT`, `STRONG`, `PROBABLE`, `POSSIBLE`).
- Test discovery scans test frameworks (pytest, Jest, JUnit, Go testing) and links test files to implementation targets.
- Boundary analysis evaluates Phase 8 conditions to generate test candidates.
- Risk scoring evaluates 14 weighted factors into a 0-100 score (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`).
- Test gaps are categorized into 11 types with evidence citations.
- Regression candidates are prioritized into `P0`-`P3` buckets.

## Consequences
- Guarantees 0% requirement invention and zero AI hallucination.
- Provides actionable, evidence-based QA intelligence for developer test planning.
