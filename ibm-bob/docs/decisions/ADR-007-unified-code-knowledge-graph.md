# ADR-007: Unified Code Knowledge Graph (UCKG)

## Status
Approved

## Context
Phase 1 through Phase 6 in IBM BOB generate rich deterministic static analysis data across repository manifests, ASTs, symbol tables, call graphs, control flow graphs, and data flow def-use chains. However, querying cross-phase intelligence (such as tracing an entry point through call sites, control flow branches, and data flows) required disjoint table joins.

## Decision
We implement **Phase 7: Unified Code Knowledge Graph (UCKG)** as the authoritative semantic consolidation layer.

Key decisions:
1. **Canonical Identity Resolution**: Map AST entities, symbols, call sites, CFG blocks, and data flow points to single canonical nodes per scan based on deterministic semantic keys.
2. **PostgreSQL as Primary Store**: Save all graph nodes, edges, snapshots, metrics, and diagnostics directly in PostgreSQL with indexed schema.
3. **Multi-Phase Provenance**: Record phase origin (`PHASE_1` through `PHASE_6`), resolution confidence (`HIGH`/`MEDIUM`/`LOW`), and resolution status (`EXACT`/`POSSIBLE`/`UNRESOLVED`).
4. **Deterministic & Static**: Require 100% deterministic static analysis without runtime code execution or LLM dependencies for factual graph generation.

## Consequences
- Enables fast, bounded graph traversals, change impact analysis, path discovery, cycle detection, and graph diffs across scan runs.
- Guarantees scan isolation and deterministic reproducibility across platforms.
