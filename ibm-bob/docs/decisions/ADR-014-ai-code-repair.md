# ADR-014: AI Automated Code Repair Architecture

## Context
Automated code repair can introduce unintended side effects, security regressions, or repository corruption if patches are applied directly or merged automatically.

## Decision
1. **Isolated Workspaces**: All patch application and validation steps occur inside disposable worktrees (`RepairWorkspace`). Direct user repository modification is strictly forbidden.
2. **Mandatory Human Approval**: AI can generate and rank candidates, but human review (`APPROVE`, `REJECT`) is mandatory before merging into primary branches.
3. **Multi-Stage Validation Matrix**: Candidates must pass syntax, AST, symbol, safe build, targeted STERE test, full regression suite (230 tests), static re-analysis, and secret leakage scans.
4. **Minimal Change Preference**: Minimal single-line boundary fixes are ranked above large refactoring candidates to reduce regression risk.

## Status
Accepted and Implemented in Phase 14.
