# ADR-004: Static Call Graph Intelligence Architecture

## Context & Problem Statement

Software analysis platforms often rely either on dynamic runtime tracing (which requires executing code and running test suites) or non-deterministic LLMs (which hallucinate non-existent call edges).

IBM BOB requires a **100% deterministic, static Call Graph Engine** that constructs accurate caller $\rightarrow$ callee relationships across multi-language codebases without executing user code.

---

## Decision Drivers

1. **Precision over Aggressive Inference**: False call edges pollute change-impact analysis and downstream logic verification.
2. **Explicit Uncertainty**: Ambiguous, dynamic, or unresolved call expressions must be preserved explicitly (`DYNAMIC`, `UNRESOLVED`, `AMBIGUOUS`) rather than silently discarded or guessed.
3. **Zero Code Execution**: Analysis must run purely on static AST nodes, scope trees, and symbol tables.

---

## Considered Options

- **Option A**: Dynamic runtime execution via tracing/profilers (Rejected — unsafe, requires dependencies and runtime environment).
- **Option B**: LLM-based call edge generation (Rejected — non-deterministic, hallucinates invalid edges).
- **Option C**: Pure static CST/AST parsing with scope-aware symbol table resolution (Selected).

---

## Decision Outcome

Adopt **Option C**. Implement static `CallSiteDetector`, `CallResolver`, and `CallGraphBuilder` with PostgreSQL relational persistence, $O(1)$ pre-indexed lookups, and Next.js web dashboard visualization.
