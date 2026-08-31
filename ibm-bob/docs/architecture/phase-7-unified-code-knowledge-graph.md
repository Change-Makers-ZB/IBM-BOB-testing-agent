# Phase 7: Unified Code Knowledge Graph (UCKG) Architecture

## Overview

The **Unified Code Knowledge Graph (UCKG)** is the central semantic foundation of IBM BOB. It consolidates all deterministic static analysis results from Phase 1 (Ingestion), Phase 2 (AST), Phase 3 (Symbols & Dependencies), Phase 4 (Call Graph), Phase 5 (Control Flow), and Phase 6 (Data Flow) into a single, versioned, queryable, provenance-aware graph representation.

---

## Architectural Principles

1. **Strict Static Analysis Only**: Zero source code execution, zero LLM usage for factual graph construction.
2. **Scan Isolation**: All nodes, edges, snapshots, and metrics strictly belong to a single `scan_id`. Cross-scan relationships are prohibited.
3. **Canonical Identity Resolution**: Single canonical node per semantic program entity within a scan, linking Phase 2 entities with Phase 3 symbols, Phase 4 call targets, Phase 5 CFGs, and Phase 6 definitions/uses.
4. **Multi-Phase Provenance**: Every node and edge records primary and supporting phase origins, resolution statuses, confidence levels, and exact source file/line coordinates.
5. **PostgreSQL as Authoritative Store**: High-performance relational database with indexing on `scan_id`, `node_type`, `canonical_key`, `edge_type`, and source/target references.

---

## Canonical Data Model

### KnowledgeGraphNode (`knowledge_graph_nodes`)
- `id`: UUID (v5 deterministic from scan_id and canonical_key)
- `scan_id`: UUID
- `node_type`: `REPOSITORY`, `FILE`, `FUNCTION`, `METHOD`, `CLASS`, `VARIABLE`, `BASIC_BLOCK`, `DEFINITION`, `USE`, `DEPENDENCY`, etc.
- `canonical_key`: `TYPE::file_path::qualified_name::line`
- `display_name`: String
- `qualified_name`: String
- `phase_origin`: String (`PHASE_1`, `PHASE_2`, `PHASE_3`, etc.)
- `semantic_status`: `RESOLVED`, `UNRESOLVED`, `EXTERNAL`, `AMBIGUOUS`

### KnowledgeGraphEdge (`knowledge_graph_edges`)
- `id`: UUID (v5 deterministic)
- `scan_id`: UUID
- `source_node_id`: Node UUID
- `target_node_id`: Node UUID
- `edge_type`: `CONTAINS`, `DECLARES`, `DEFINES`, `REFERENCES`, `CALLS`, `FLOWS_TO`, `DATA_FLOWS_TO`, `DEPENDS_ON`
- `phase_origin`: String
- `resolution_status`: `EXACT`, `POSSIBLE`, `AMBIGUOUS`, `UNRESOLVED`
- `confidence`: `HIGH`, `MEDIUM`, `LOW`

---

## Analysis Pipeline & Verification

1. **Stage 1–6 Execution**: Ingests files, ASTs, symbols, calls, CFGs, and data flows.
2. **Stage 7–10 Normalization**: Resolves duplicate nodes into canonical entities and builds provenance records.
3. **Stage 11 Validation**: Enforces integrity constraints (no orphan edges, valid coordinates, scan isolation).
4. **Stage 12–14 Snapshot & Persistence**: Saves authoritative graph snapshot, metrics, and diagnostics.
