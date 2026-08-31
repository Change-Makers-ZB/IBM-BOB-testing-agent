# ADR-003: Symbol Resolution Architecture & Determinism

## Context

Phase 3 of IBM BOB introduces symbol resolution, reference extraction, and module dependency tracking across heterogeneous programming languages.

## Decision

1. **Deterministic Static Resolution as Primary Engine**: Symbol resolution MUST rely on formal lexical scope traversal, module path lookup algorithms, and standard library registries. LLMs MUST NOT be used for primary symbol resolution.
2. **Zero Code Execution Guarantee**: Code, build tools (`npm`, `pip`, `maven`, `gradle`, `dotnet`), and package managers MUST NEVER be executed during analysis.
3. **Explicit Resolution Status**: References MUST be explicitly marked as `RESOLVED`, `UNRESOLVED`, `AMBIGUOUS`, `EXTERNAL`, `DYNAMIC`, or `UNSUPPORTED`. Uncertainty is recorded explicitly rather than hidden behind fuzzy guesses.
4. **Relational Authority**: PostgreSQL remains the authoritative relational store for all symbol models.

## Consequences

- Guarantees 100% reproducible analysis across environments.
- Protects the environment from arbitrary code execution during repository scans.
- Provides predictable data models for Phase 4 (Call Graph) and Phase 5 (Control Flow Graph).
