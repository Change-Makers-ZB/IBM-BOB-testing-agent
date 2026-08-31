# Phase 14 Architecture: Intelligent Code Repair & Autonomous Fix Validation Engine (ICRE)

## 1. Executive Summary
Phase 14 introduces **ICRE (Intelligent Code Repair Engine)** to the IBM BOB platform. Synthesizing diagnosed Phase 13 defects, root causes, AST symbols, call graphs, and requirements, ICRE generates evidence-grounded repair hypotheses and candidate patches. It validates patches inside isolated temporary workspaces (`RepairWorkspace`) via multi-stage static, build, security, and STERE regression test execution without ever mutating user production code directly.

---

## 2. Core Architecture & Safety Principles
- **Rule 1: Zero Direct Modification of User Repository**: Patch generation and validation operate exclusively inside isolated temporary workspaces (`RepairWorkspace`). User source files are NEVER modified directly.
- **Rule 2: Zero Automatic Merging**: AI-generated patches can reach `REVIEW_REQUIRED` or `READY_FOR_MERGE`, but can NEVER automatically merge into the primary branch without explicit human approval.
- **Rule 3: Complete Patch Provenance**: Every generated fix candidate maintains before state, after state, machine-readable unified diff, human explanation, evidence provenance, validation results, and risk assessment.
- **Rule 4: Minimal Patch Principle**: ICRE enforces the Minimal Patch Principle, rejecting candidates that introduce unnecessary refactoring outside defect boundaries.
