# Phase 4 — Call Graph Intelligence Architecture

## Overview

Phase 4 (**Call Graph Intelligence Engine**) transforms the symbol, reference, and module dependency models from Phase 3 into a **deterministic static Call Graph Engine**.

It identifies possible caller $\rightarrow$ callee relationships across functions, methods, constructors, super calls, callbacks, async calls, and imported symbols without executing repository code or using non-deterministic LLMs.

---

## Call Model & Schema

Phase 4 introduces two core PostgreSQL relational entities:

### 1. `CallSite`
Represents a specific invocation expression in source code:
- `id`: Deterministic SHA-256 UUID based on scan, file, line/column, and callee name.
- `caller_symbol_id`: Enclosing function/method or null for module-level initialization.
- `callee_symbol_id`: Target symbol UUID (if resolved).
- `call_kind`: `FUNCTION_CALL`, `METHOD_CALL`, `CONSTRUCTOR_CALL`, `SUPER_CALL`, `CALLBACK`, `ASYNC_CALL`, `EXTERNAL_CALL`, `UNKNOWN_CALL`.
- `resolution_status`: `RESOLVED`, `UNRESOLVED`, `AMBIGUOUS`, `EXTERNAL`, `DYNAMIC`.
- `dispatch_kind`: `DIRECT`, `STATIC`, `VIRTUAL`, `INTERFACE`, `INHERITED`, `DYNAMIC`.

### 2. `CallEdge`
Represents a directed edge between a caller symbol and a callee symbol:
- `caller_symbol_id` $\rightarrow$ `callee_symbol_id`.
- `edge_type`: `DIRECT`, `STATIC`, `VIRTUAL`, `DYNAMIC`, `CALLBACK`, `CONSTRUCTOR`, `SUPER`, `EXTERNAL`.

---

## Core Analysis Pipeline

1. **`CallSiteDetector`**: Scans normalized tree-sitter AST nodes to identify all call expressions and maps them to enclosing caller scopes.
2. **`CallResolver`**: Resolves callee names against local file symbols, standard library registries, and global scan symbols using $O(1)$ pre-indexed lookups.
3. **`EntryPointDetector`**: Identifies confirmed entry points (`main()`, `if __name__ == '__main__'`) and heuristic entry candidates (`app`, `cli`, `handler`).
4. **`ReachabilityAnalyzer`**: Bounded graph traversal algorithms (`find_path`, `find_callers`, `find_callees`, `find_transitive_callers`).

---

## Performance & Scalability

- **Pre-Indexed Lookups**: $O(1)$ hash maps for symbol names ensure linear time complexity $O(N)$ over call sites.
- **Benchmark Performance**: Resolves 20,000+ synthetic call sites in under **0.15 seconds** (> 130,000 call sites/sec).
