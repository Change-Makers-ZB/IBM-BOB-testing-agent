# ADR-015: Continuous Quality Intelligence & Quality Gates Architecture

## Context
Running full regression test suites for every minor commit or documentation change is computationally wasteful and slows developer feedback. Conversely, unvalidated changes in financial or authentication modules can introduce high-severity defects.

## Decision
1. **Change-Aware Analysis & Risk-Aware Execution**: Lightweight validation for documentation changes (`LOW` risk); expanded targeted validation for payment or authentication changes (`HIGH` / `CRITICAL` risk).
2. **Deterministic Quality Gates**: Quality gate decisions (`PASS`, `FAIL`, `WARN`, `BLOCKED`) must be evidence-backed and transparent. AI reasoning cannot override or bypass gates.
3. **Infrastructure Failure Separation**: Runner or environment timeouts (`INFRASTRUCTURE_ERROR`) are strictly separated from product code defects (`PRODUCT_DEFECT`).
4. **Audited Human Overrides**: Emergency gate overrides (`OVERRIDE_APPROVE`) require explicit user identification, business reasoning, and immutable audit logs.

## Status
Accepted and Implemented in Phase 15.
