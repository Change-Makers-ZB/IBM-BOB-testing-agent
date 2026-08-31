# ADR-006: Phase 6 Data Flow Intelligence Engine Architecture

## Status
Approved

## Context
Phase 6 requires a reusable, static Data Flow Intelligence Engine for tracking value definitions, uses, reaching definitions, live variables, parameter/return flows, and dead stores across multiple programming languages.

## Decision

1. **Strictly Static Analysis**:
   - The engine must NEVER execute repository code, application binaries, build tools, or package managers.
   - LLMs are not permitted to invent or hallucinate data flow edges.
   - Dynamic behaviors (reflection, eval, opaque native calls) are modeled explicitly as `DYNAMIC` or `UNKNOWN`.

2. **Worklist Fixpoint Solver Architecture**:
   - Reusable `DataFlowEngine` operates over Phase 5 `ControlFlowGraph` basic blocks.
   - Forward pass computes Reaching Definitions ($OUT[B] = GEN[B] \cup (IN[B] - KILL[B])$).
   - Backward pass computes Live Variables ($LIVE_IN[B] = USE[B] \cup (LIVE_OUT[B] - DEF[B])$).

3. **Bounded Interprocedural Propagation**:
   - Call site argument-to-parameter and return-to-caller value transfers are propagated up to configurable depth limits (default 5).
   - Function summaries (`FunctionDataFlowSummary`) encapsulate side-effects and global/field mutations for efficient modular re-use.

4. **Explicit Uncertainty Representation**:
   - All data-flow edges carry explicit `confidence` (`EXACT`, `HIGH`, `MEDIUM`, `LOW`) and `status` (`RESOLVED`, `POSSIBLE`, `AMBIGUOUS`, `UNKNOWN`, `DYNAMIC`, `UNSUPPORTED`).

5. **Storage & Persistence**:
   - PostgreSQL remains authoritative for all Data Flow entities and metrics.
   - Neo4j projection creates `DEFINES`, `USES`, `FLOWS_TO`, `PARAMETER_TO`, and `RETURNS_TO` relationships.

## Consequences
- Deterministic, fast, and repeatable data flow extraction without runtime execution security risks.
- Provides solid foundations for future phases (Taint Analysis, Vulnerability Reasoning, AI Code Reasoning, Impact Analysis).
