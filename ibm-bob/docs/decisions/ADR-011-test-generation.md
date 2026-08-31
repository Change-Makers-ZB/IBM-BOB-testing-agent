# ADR-011: Evidence-Based Test Generation & Security Guardrails Architecture

## Status
Approved

## Context
Phase 11 converts Phase 10 QA intelligence into executable test code, test designs, synthetic test data, and verifiable oracles.

## Decision Drivers
1. **Critical Separation**: Phase 10 answers "WHAT SHOULD BE TESTED?", Phase 11 answers "HOW SHOULD IT BE TESTED?", and Phase 12 answers "DOES IT ACTUALLY PASS?". Phase 11 does not execute tests against production runtimes.
2. **Zero Requirement Invention**: Test data constraints and oracles must strictly derive from static code, contracts, OpenAPI specs, and Phase 10 evidence. Missing values use explicit `TODO_REVIEW_REQUIRED` placeholders.
3. **Security Guardrails**: All generated code is statically scanned for destructive commands (`rm -rf`), credential leaks, and production URLs before saving.
4. **Human Review Requirement**: AI-generated executable tests are set to `DRAFT` / `REVIEW_REQUIRED` and cannot automatically transition to `APPROVED` without explicit human review.

## Decision
We implement Phase 11 as an async pipeline stage (`MasterTestEngine`) integrated into the FastAPI backend and Next.js 14 frontend dashboard.

- `TestDesignEngine` builds structured AAA test designs.
- `TestDataEngine` generates synthetic test data records and equivalence partitions.
- `OracleEngine` derives verifiable return value, exception, and API response assertions.
- `TestCodeValidator` enforces Python AST syntax parsing and security guardrails.
- `TestSmellAnalyzer` detects quality smells (`WEAK_ASSERTION`, `OVER_MOCKING`).
- `TestStalenessDetector` tracks evidence provenance fingerprints to mark test artifacts `CURRENT` or `STALE`.

## Consequences
- Guarantees production safety and prevents execution of destructive code.
- Ensures generated tests conform to project conventions and static evidence.
