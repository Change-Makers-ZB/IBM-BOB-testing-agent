# ADR-013: Defect Intelligence & Failure Diagnosis Architecture

## Context
Raw test failures and static analysis alerts are noisy. Misclassifying test environment failures as product bugs wastes developer time and creates duplicate issue records.

## Decision
1. **Failure vs Defect Taxonomy**: Separate test failures into `PRODUCT_FAILURE`, `TEST_FAILURE`, `ENVIRONMENT_FAILURE`, and `INFRASTRUCTURE_FAILURE`. Only genuine application logic or contract mismatches create `Defect` records.
2. **Deterministic Fingerprinting & Clustering**: Stack traces are normalized to sha256 fingerprints to group related failures into `FailureCluster` records and flag `POSSIBLE_DUPLICATE` candidates.
3. **Mandatory Human Confirmation**: AI reasoning provides causal chain hypotheses (`RootCauseAnalysis`) and reproduction plans (`ReproductionPlan`), but human triage review (`CONFIRM`, `REJECT`) is required to confirm defects.
4. **Non-Destructive Fix Suggestions**: Fix concepts (`FixSuggestion`) are generated for developer review without direct production code mutation.

## Status
Accepted and Implemented in Phase 13.
