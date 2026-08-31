# Phase 6: Data Flow Intelligence Engine Architecture

## Overview

The Data Flow Intelligence Engine in IBM BOB is a production-grade, purely static analysis framework designed to compute variable definition-use relationships, reaching definitions, live variable ranges, value transfer dependencies, and diagnostic anomalies across multi-language codebases without code execution or LLM hallucination.

## Core Capabilities

1. **Definition & Use Extraction**:
   - 15 Definition categories (`ASSIGNMENT`, `DECLARATION`, `PARAMETER`, `AUGMENTED_ASSIGNMENT`, `DESTRUCTURING`, `LOOP_VARIABLE`, `EXCEPTION_VARIABLE`, `FIELD_ASSIGNMENT`, etc.)
   - 11 Use categories (`READ`, `CONDITION`, `ARGUMENT`, `RETURN`, `RECEIVER`, `INDEX`, `ATTRIBUTE`, `ITERATION`, etc.)

2. **Fixpoint Worklist Engine**:
   - Reusable `DataFlowEngine` implementing forward and backward lattice fixpoint iteration over CFG basic blocks.
   - Guaranteed convergence via worklist state change detection and maximum iteration safeguards.

3. **Forward & Backward Analysis**:
   - **Reaching Definitions**: Computes `IN[B]` and `OUT[B]` sets using $OUT[B] = GEN[B] \cup (IN[B] - KILL[B])$. Builds explicit Def-Use chains.
   - **Live Variable Analysis**: Computes `LIVE_IN[B]` and `LIVE_OUT[B]` sets using $LIVE_IN[B] = USE[B] \cup (LIVE_OUT[B] - DEF[B])$. Builds variable live ranges and lifetimes.

4. **Interprocedural & Transitive Value Transfer**:
   - Parameter flow ($caller.arg \rightarrow callee.param$)
   - Return flow ($callee.return \rightarrow caller.var$)
   - Closure capture detection ($outer.sym \rightarrow inner.sym$)
   - Function summaries (`FunctionDataFlowSummary`) capturing global reads/writes, field mutations, and exception potential.

5. **Diagnostic Anomaly Detection**:
   - **Possible Uninitialized Use**: Reads of symbols without any reaching definition.
   - **Dead Definition**: Definitions whose values are overwritten before any read.
   - **Dead Store**: Assignments to variables that are never read and not live at exit.

6. **Storage & Projection**:
   - SQLAlchemy PostgreSQL/SQLite schema: `data_definitions`, `data_uses`, `def_use_edges`, `data_flow_edges`, `data_flow_facts`, `data_flow_summaries`, `variable_lifetimes`, `data_flow_metrics`.
   - Property graph projection support for Neo4j (`DEFINES`, `USES`, `FLOWS_TO`, `PARAMETER_TO`, `RETURNS_TO`).

## API Endpoints

- `GET /api/v1/scans/{scan_id}/data-flow/summary`
- `GET /api/v1/scans/{scan_id}/data-flow/definitions`
- `GET /api/v1/scans/{scan_id}/data-flow/uses`
- `GET /api/v1/scans/{scan_id}/data-flow/edges`
- `GET /api/v1/scans/{scan_id}/data-flow/uninitialized`
- `GET /api/v1/scans/{scan_id}/data-flow/dead-definitions`
- `GET /api/v1/scans/{scan_id}/data-flow/dead-stores`
- `GET /api/v1/symbols/{symbol_id}/data-flow`
- `GET /api/v1/symbols/{symbol_id}/definitions`
- `GET /api/v1/symbols/{symbol_id}/uses`
- `GET /api/v1/symbols/{symbol_id}/lifetime`
- `GET /api/v1/functions/{symbol_id}/data-flow-summary`
- `GET /api/v1/cfgs/{cfg_id}/data-flow`
