# IBM BOB — AI Software Logic & QA Intelligence Engine

> **Production-Grade, Evidence-Grounded AI Software Logic, Quality, Release, Production Runtime & Predictive Engineering Intelligence Platform across 18 Architectural Phases.**

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Phases](https://img.shields.io/badge/phases-1--18%20COMPLETE-blue.svg)]()
[![Backend](https://img.shields.io/badge/backend-Python%203.12%2B%20%7C%20FastAPI-blue)]()
[![Frontend](https://img.shields.io/badge/frontend-Next.js%2014%20%7C%20React%2018%20%7C%20TypeScript-black)]()
[![Tests](https://img.shields.io/badge/tests-329%20PASSED%20(100%25)-brightgreen.svg)]()
[![TypeScript](https://img.shields.io/badge/typecheck-0%20errors-brightgreen.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

---

## 📋 Table of Contents

- [📌 Executive Summary](#-executive-summary)
- [🏛️ System Architecture Topology](#️-system-architecture-topology)
- [🔬 Complete 18-Phase Functional Deep-Dive](#-complete-18-phase-functional-deep-dive)
- [🛠️ Polyglot Language & Grammar Support](#️-polyglot-language--grammar-support)
- [📊 Multi-Format Architectural Reporting Engine](#-multi-format-architectural-reporting-engine)
- [💻 Tech Stack & Monorepo Structure](#-tech-stack--monorepo-structure)
- [🚀 Quick Start & Installation Guide](#-quick-start--installation-guide)
  - [1. Prerequisites](#1-prerequisites)
  - [2. Backend Setup (FastAPI)](#2-backend-setup-fastapi)
  - [3. Frontend Setup (Next.js 14)](#3-frontend-setup-nextjs-14)
- [🧪 Running Test Suites, Benchmarks & Demos](#-running-test-suites-benchmarks--demos)
  - [Running the Backend Pytest Suite](#running-the-backend-pytest-suite)
  - [Running Frontend Typechecks & Linting](#running-frontend-typechecks--linting)
  - [Running Individual Phase Pipeline Benchmarks](#running-individual-phase-pipeline-benchmarks)
  - [Running Interactive Demos](#running-interactive-demos)
- [🌐 REST API Reference](#-rest-api-reference)
- [🖥️ Frontend Web Dashboard Features](#️-frontend-web-dashboard-features)
- [🔒 Security & Deterministic Verification](#-security--deterministic-verification)
- [📜 License](#-license)

---

## 📌 Executive Summary

**IBM BOB** is an enterprise-grade, end-to-end software logic intelligence platform. Built upon compiler theory, formal methods, and modern generative AI guardrails, it provides automated, evidence-grounded insights into software repositories without hallucination.

The platform spans **18 distinct architectural phases**, executing a continuous analysis pipeline from raw source code ingestion to predictive failure forecasting:
1. **Static Program Analysis (Phases 01–07)**: Multi-language Tree-sitter CST/AST parsing, lexical scope resolution, interprocedural call graphs, intraprocedural control flow graphs (CFGs), reaching-definition data flow taint tracking, and the Unified Code Knowledge Graph (UCKG).
2. **Logic & AI Reasoning (Phases 08–09)**: Deterministic vulnerability detection, condition solvers, and the AI Code Reasoning Engine (ACRE) enforcing 100% citation grounding and 0% LLM hallucination.
3. **Dynamic QA & Test Synthesis (Phases 10–12)**: Risk-weighted test coverage mapping, boundary condition partitioning, AAA unit test synthesis, mutation scoring, and containerized/sandboxed test execution.
4. **Autonomous Operations & Quality Lifecycle (Phases 13–18)**: Defect root cause analysis, automated patch repair recipes, continuous quality gates, release readiness Go/No-Go guardrails, OpenTelemetry (OTLP) APM production correlation, and predictive failure forecasting.

---

## 🏛️ System Architecture Topology

```mermaid
flowchart TD
    subgraph Layer1["Phases 1–7: Static Code Analysis & Knowledge Graph"]
        P01["P01: Ingestion & Cataloging<br/>(SHA-256, Path Security)"] --> P02["P02: Multi-Language AST/CST<br/>(Tree-sitter & Native AST)"]
        P02 --> P03["P03: Symbol & Scope Resolution<br/>(Lexical Scopes, FQN, Imports)"]
        P03 --> P04["P04: Interprocedural Call Graph<br/>(Call Sites, Virtual Dispatch)"]
        P04 --> P05["P05: Control Flow Graphs (CFG)<br/>(Basic Blocks, Cyclomatic Complexity)"]
        P05 --> P06["P06: Static Data Flow Analysis<br/>(Def-Use Chains, Taint Tracking)"]
        P06 --> P07["P07: Unified Code Knowledge Graph<br/>(UCKG Graph-RAG Topology)"]
    end

    subgraph Layer2["Phases 8–9: Logic Intelligence & AI Reasoning"]
        P07 --> P08["P08: Logic & Defect Engine<br/>(Path Traversal, Leaks, Solvers)"]
        P08 --> P09["P09: AI Reasoning Engine (ACRE)<br/>(0% Hallucination, Graph Citations)"]
    end

    subgraph Layer3["Phases 10–12: Dynamic QA & Automated Test Generation"]
        P09 --> P10["P10: QA & Boundary Intelligence<br/>(Equivalence Partitioning, Risks)"]
        P10 --> P11["P11: Intelligent Test Generation<br/>(AAA Unit Tests, Mocks, Oracles)"]
        P11 --> P12["P12: Secure Test Execution<br/>(Containerized Sandbox, Coverage)"]
    end

    subgraph Layer4["Phases 13–18: Autonomous Repair, Quality & Production Ops"]
        P12 --> P13["P13: Defect & Flakiness Engine<br/>(Root Cause Analysis, Clustering)"]
        P13 --> P14["P14: AI Code Repair & Refactor<br/>(Patch Synthesis & Verification)"]
        P14 --> P15["P15: Continuous Quality Gates<br/>(Dynamic Test Selection, CI Gates)"]
        P15 --> P16["P16: Release Readiness Guardrails<br/>(Composite Go/No-Go Decision)"]
        P16 --> P17["P17: Production Telemetry & APM<br/>(OTLP Traces, Logs, EWMA Anomaly)"]
        P17 --> P18["P18: Predictive Quality Intelligence<br/>(Failure Forecasting, Churn Risk)"]
    end
```

---

## 🔬 Complete 18-Phase Functional Deep-Dive

| Phase | Engine & Module | Core Architecture & Algorithms | Deterministic Output & Capabilities | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Phase 01** | **Repository Ingestion & Cataloging**<br/>`app.ingestion` | Recursive repository walker, SHA-256 integrity digest, directory traversal mitigation (`../`), MIME/magic binary detection, and regex-driven secret redaction. | Canonical repository manifest, file catalog, language distribution statistics, and secure file ingestion. | ✅ Complete |
| **Phase 02** | **Multi-Language AST / CST Parsing**<br/>`app.analysis.ast` | Level-1 Tree-sitter CST and Level-2 normalized AST across 12+ grammars. Extracts functions, classes, decorators, imports, docstrings, and byte-range spans. | Normalized AST tree schemas, syntax diagnostics, token counts, and structural complexity metrics. | ✅ Complete |
| **Phase 03** | **Symbol & Scope Resolution**<br/>`app.analysis.symbol` | Lexical Scope Trees (Global, Module, Class, Function, Block). Cross-module import linking (`ImportResolver`), alias resolution, and FQN indexing. | Symbol definition/reference tables, scope hierarchy trees, 98%+ reference resolution rate. | ✅ Complete |
| **Phase 04** | **Interprocedural Call Graph**<br/>`app.analysis.callgraph` | Call site detection, polymorphic dispatch, higher-order callback resolution, recursive cycle detection, and dead function pruning. | Directed caller → callee invocation topologies, invocation frequency maps, and reachability graphs. | ✅ Complete |
| **Phase 05** | **Control Flow Graphs (CFG)**<br/>`app.analysis.controlflow` | Basic block decomposition (single-entry, single-exit), branch condition analysis, dominator tree computation, and natural loop detection. | CFG basic block graphs, McCabe cyclomatic complexity scores, and dead/unreachable code detection. | ✅ Complete |
| **Phase 06** | **Static Data Flow & Taint**<br/>`app.analysis.dataflow` | Monotone lattice fixpoint iteration, reaching definitions computation, live variable analysis, parameter-to-return propagation. | Def-use chains, uninitialized variable read detection, dead store elimination, and static taint propagation. | ✅ Complete |
| **Phase 07** | **Unified Code Knowledge Graph (UCKG)**<br/>`app.analysis.knowledgegraph` | Multi-layer graph fusion merging AST nodes, symbols, call edges, CFG blocks, and data flows with 100% line/col provenance. | Graph-RAG topology, canonical entity registry, bidirectional graph queries, and zero dangling references. | ✅ Complete |
| **Phase 08** | **Logic Intelligence & Defect Engine**<br/>`app.analysis.logic` | SMT condition solving, boolean subsumption analysis, resource leak detection (unclosed handles/files), path traversal, and null safety. | Categorized findings: Confirmed proofs vs Probable findings, severity weighting (Critical/High/Med/Low). | ✅ Complete |
| **Phase 09** | **AI Reasoning Engine (ACRE)**<br/>`app.analysis.ai` | Strictly grounded semantic code reasoning. Audits every claim against verified UCKG graph citations and source byte offsets. | Zero-hallucination code explanations, semantic audit trails, and citation verification badges. | ✅ Complete |
| **Phase 10** | **QA & Boundary Intelligence**<br/>`app.analysis.qa` | Requirement extraction, equivalence partitioning, boundary condition generation (min-1, min, max, max+1, null, empty, extreme values). | Risk-weighted test coverage mapping, uncovered path prioritization, and QA gap analysis. | ✅ Complete |
| **Phase 11** | **Intelligent Test Generation**<br/>`app.analysis.test_engine` | Automated Arrange-Act-Assert (AAA) unit and integration test synthesis, boundary value assertions, and mock templates. | Synthesized executable test suites, test smell detection (assertion roulette, mystery guest), mutation scoring. | ✅ Complete |
| **Phase 12** | **Secure Test Execution & Runner**<br/>`app.analysis.execution` | Sandboxed and containerized test execution runner with strict RAM, CPU, and timeout enforcement. | Line, branch, and condition coverage metrics, isolated execution logs, and runtime memory profiling. | ✅ Complete |
| **Phase 13** | **Defect & Flakiness Engine**<br/>`app.analysis.defects` | Automated root cause analysis (RCA), stack trace parsing, failure clustering, and flaky test detection via statistical variance. | Flakiness confidence scores, defect deduplication clusters, and regression failure signatures. | ✅ Complete |
| **Phase 14** | **AI Code Repair & Refactoring**<br/>`app.analysis.repairs` | Automated patch synthesis, AST diff generation, candidate patch evaluation, and sandbox regression validation. | Validated multi-candidate code patches, unified diffs, and safe refactoring recipes. | ✅ Complete |
| **Phase 15** | **Continuous Quality Gates (CQI)**<br/>`app.analysis.quality` | Configurable quality gate policies (coverage thresholds, zero critical defects, max cyclomatic complexity). Dynamic impacted test selection. | CI/CD build gate decisions (PASS / WARN / BLOCK), regression safety scores, and gate enforcement logs. | ✅ Complete |
| **Phase 16** | **Release Readiness Guardrails**<br/>`app.analysis.releases` | Composite release risk index combining test health, defect backlog, security posture, code churn, and compliance verification. | Automated Go / No-Go release decisions, compliance audit reports, and automated release notes. | ✅ Complete |
| **Phase 17** | **Production Runtime Telemetry**<br/>`app.analysis.runtime` | OpenTelemetry (OTLP) APM ingestion. Maps production runtime errors and latency anomalies directly to source code AST nodes. | Real-time APM telemetry correlation, EWMA anomaly alerts, incident classification, and hot-path mapping. | ✅ Complete |
| **Phase 18** | **Predictive Quality Intelligence**<br/>`app.analysis.predictions` | Defect forecasting models trained on commit churn, code complexity, and historical failure patterns. | Defect probability forecasts per module, PR regression risk scores, and tech debt forecast curves. | ✅ Complete |

---

## 🛠️ Polyglot Language & Grammar Support

IBM BOB incorporates both **Tree-sitter concrete syntax tree parsers** and **native language AST normalizers**:

| Language | Grammars & Extensions | AST / CST Parser Support | Scope & Call Graph |
| :--- | :--- | :--- | :--- |
| **Python** | `.py`, `.pyi` | Tree-sitter Python + Native AST with Type Annotations | Full Scope Tree, Class MRO, Interprocedural Calls |
| **TypeScript** | `.ts`, `.tsx` | Tree-sitter TypeScript (TSX / JSX syntax) | Module Imports, Function Scopes, Call Sites |
| **JavaScript** | `.js`, `.jsx`, `.mjs`, `.cjs` | Tree-sitter JavaScript (ES2024+) | Lexical Scopes, Closures, Call Resolution |
| **Go** | `.go` | Tree-sitter Go | Package Symbols, Struct Methods, Function Calls |
| **Java** | `.java` | Tree-sitter Java 21+ | Classes, Interfaces, Inheritance, Method Invocations |
| **C++ / C** | `.cpp`, `.cc`, `.cxx`, `.h`, `.hpp`, `.c` | Tree-sitter C / C++ | Structs, Namespaces, Functions |
| **C#** | `.cs` | Tree-sitter C# (.NET Core) | Classes, Properties, Methods |
| **SQL** | `.sql` (PostgreSQL, MySQL, SQLite, ANSI) | SQLGlot AST Parser & Semantic Normalizer | Table References, Projections, CTEs, Joins |
| **Markup & Styles** | `.html`, `.css` | Tree-sitter HTML5 & CSS3 | DOM Nodes, Selectors, Rules |
| **Configs & Docs** | `.json`, `.yaml`, `.yml`, `.md` | Tree-sitter JSON, PyYAML, CommonMark | Data Hierarchy, Key-Value Structures, Headings |

---

## 📊 Multi-Format Architectural Reporting Engine

IBM BOB features an end-to-end architectural reporting suite that generates publication-quality executive reports:

### Formats Available
1. **Markdown (`.md`)**: Full structured documentation formatted with GitHub Flavored Markdown, code diffs, and tables.
2. **Styled HTML (`.html`)**: Standalone, styled executive report with dark mode (`#0f172a`), responsive typography, syntax-highlighted code blocks, and `@media print` stylesheets for one-click browser-to-PDF printing.
3. **PDF (`.pdf`)**: Downloadable formatted PDF reports generated from deterministic scan facts.

### Report Tiers
- **Master Scan Analysis Report & 18-Phase Blueprint**:
  Aggregates metrics and blueprints across all 18 phases for a given scan into a single comprehensive executive document.
  - Endpoint: `GET /api/v1/reports/scans/{scan_id}/download?format=md|html|pdf`
- **Individual Phase Reports (Phase 01 through Phase 18)**:
  Detailed engineering blueprints, system status, test logic specifications, and assertion criteria for each phase.
  - Endpoints:
    - View Text: `GET /api/v1/reports/phase{N}`
    - Download: `GET /api/v1/reports/phase{N}/download?format=md|html|pdf`

### Interactive Web UI Capabilities
- **In-App Modal Preview (`ReportViewerModal`)**: View formatted reports instantly inside the dashboard without leaving the page.
- **Dedicated Browser Tab Preview**: Render reports in raw HTML mode with full responsive styling.
- **One-Click Instant Downloads**: Download `.md` or `.html` directly from the **Download / View Reports** menu.

---

## 💻 Tech Stack & Monorepo Structure

### Backend (`apps/api`)
- **Runtime**: Python 3.12+ (tested & verified on Python 3.14)
- **Web Framework**: FastAPI (Async ASGI with Uvicorn)
- **Database & ORM**: SQLite (Async with `aiosqlite`) / PostgreSQL with Async SQLAlchemy 2.0 & Alembic migrations
- **Compilers & Parsers**: Tree-sitter, PyCG, custom CFG/Data-Flow engines, SQLGlot
- **Validation**: Pydantic v2 & `pydantic-settings`
- **Testing**: Pytest, `pytest-asyncio`, `pytest-cov` (**329 passing tests**, 100% pass rate)

### Frontend (`apps/web`)
- **Framework**: Next.js 14 (App Router)
- **UI & State**: React 18, TypeScript (Strict Mode, 0 errors)
- **Styling**: Vanilla TailwindCSS with custom glassmorphism and dark-mode color palette
- **Icons**: Lucide React
- **Data Fetching**: REST API integration with real-time polling and status transitions

### Monorepo Layout

```
IBM-BOB-testing-agent/
├── .venv/                              # Python 3.12+ virtual environment
├── README.md                           # Master project documentation
├── ibm-bob/                            # Core IBM BOB workspace
│   ├── apps/
│   │   ├── api/                        # FastAPI Backend Application
│   │   │   ├── app/
│   │   │   │   ├── analysis/           # Engines: AST, Symbols, CFG, DataFlow, UCKG, etc.
│   │   │   │   ├── api/v1/             # REST Endpoints (25+ routers)
│   │   │   │   ├── config/             # App settings, database engine, logging
│   │   │   │   ├── ingestion/          # Repository walker, hashing, path security
│   │   │   │   ├── models/             # SQLAlchemy async database models
│   │   │   │   ├── reports/            # Pre-generated architectural reports
│   │   │   │   ├── repositories/       # Data access repositories
│   │   │   │   ├── schemas/            # Pydantic v2 schemas
│   │   │   │   └── services/           # Business logic & orchestrators
│   │   │   ├── tests/                  # Unit & Integration test suites (329 tests)
│   │   │   └── pyproject.toml          # Backend dependencies & tool configs
│   │   └── web/                        # Next.js 14 Web Frontend
│   │       ├── app/                    # Next.js App Router pages
│   │       │   ├── (shell)/
│   │       │   │   ├── dashboard/      # Master analytics dashboard
│   │       │   │   ├── projects/       # Projects & Phase Explorers
│   │       │   │   │   └── [projectId]/phases/ # 18-Phase Dashboard Panels
│   │       │   │   └── scans/[scanId]/ # Scan detail console (17 analysis tabs)
│   │       ├── components/             # Reusable UI widgets & modal viewers
│   │       └── package.json            # Frontend dependencies
│   ├── artifacts_phase01/ ... 06/      # Phase execution artifacts (CSV, HTML, JSON, PDF)
│   ├── test_phase01_pipeline.py ... 18 # E2E Phase Pipeline benchmarks
│   ├── demo_phase2.py ... 07           # Standalone interactive CLI demos
│   ├── Makefile                        # Dev automation targets
│   └── docker-compose.yml              # Container infrastructure (PostgreSQL, etc.)
```

---

## 🚀 Quick Start & Installation Guide

### 1. Prerequisites
- **Python**: 3.12 or higher
- **Node.js**: 20+ with `npm`
- **Package Manager**: `uv` (recommended for ultra-fast installs) or standard `pip`

---

### 2. Backend Setup (FastAPI)

Navigate to the project root and set up your Python virtual environment:

#### Using `uv` (Recommended):
```powershell
# Create virtual environment
uv venv .venv --python 3.12

# Activate virtual environment
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat
# Linux / macOS:
source .venv/bin/activate

# Install dependencies in editable mode
uv pip install -e "ibm-bob/apps/api[dev]" psutil numpy
```

#### Using standard `pip`:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e "ibm-bob/apps/api[dev]" psutil numpy
```

#### Launching the Backend Server:
```powershell
cd ibm-bob/apps/api
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
> *Tip: If port `8000` is in use, pass `--port 8005`.*

- **Interactive Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **API Health Check**: [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

---

### 3. Frontend Setup (Next.js 14)

Open a new terminal window:

```powershell
cd ibm-bob/apps/web

# Install packages
npm install

# Start Next.js development server
npm run dev
```

- **Web Dashboard**: [http://localhost:3000](http://localhost:3000)

---

## 🧪 Running Test Suites, Benchmarks & Demos

### Running the Backend Pytest Suite
Activate your virtual environment and run the complete test suite:

```powershell
cd ibm-bob/apps/api

# Run all unit and integration tests
python -m pytest tests/ -v
```
> **Current Test Status**: `329 passed in 15.88s` (100% pass rate).

```powershell
# Run only unit tests (280+ tests)
python -m pytest tests/unit -v

# Run only integration tests (40+ tests)
python -m pytest tests/integration -v
```

### Running Frontend Typechecks & Linting
```powershell
cd ibm-bob/apps/web

# Run TypeScript typecheck
npx tsc --noEmit
# Status: 0 errors

# Run ESLint
npm run lint
```

### Running Individual Phase Pipeline Benchmarks
Execute end-to-end benchmark pipelines for each phase:

```powershell
# Phase 1 to Phase 6 core pipelines
python ibm-bob/test_phase01_pipeline.py
python ibm-bob/test_phase02_pipeline.py
python ibm-bob/test_phase03_pipeline.py
python ibm-bob/test_phase04_pipeline.py
python ibm-bob/test_phase05_pipeline.py
python ibm-bob/test_phase06_pipeline.py

# Advanced pipelines (Phase 7 to 18)
python ibm-bob/test_phase07_pipeline.py
python ibm-bob/test_phase08_pipeline.py
python ibm-bob/test_phase09_pipeline.py
python ibm-bob/test_phase10_pipeline.py
python ibm-bob/test_phase11_pipeline.py
python ibm-bob/test_phase12_pipeline.py
python ibm-bob/test_phase13_pipeline.py
python ibm-bob/test_phase14_pipeline.py
python ibm-bob/test_phase15_pipeline.py
python ibm-bob/test_phase16_pipeline.py
python ibm-bob/test_phase17_pipeline.py
python ibm-bob/test_phase18_pipeline.py
```

### Running Interactive Demos
```powershell
# AST & Symbol Demonstrations
python ibm-bob/demo_phase2.py
python ibm-bob/demo_phase3.py

# Call Graph, CFG & Data Flow Demonstrations
python ibm-bob/demo_phase4.py
python ibm-bob/demo_phase5.py
python ibm-bob/demo_phase6.py
python ibm-bob/demo_phase7.py
```

---

## 🌐 REST API Reference

The backend exposes an extensive RESTful API organized by functional domain:

### Ingestion & Projects
- `POST /api/v1/projects` — Create project
- `GET /api/v1/projects` — List all projects
- `POST /api/v1/projects/{project_id}/repositories` — Register repository (with path security checks)
- `POST /api/v1/repositories/{repo_id}/scans` — Trigger an 18-phase deterministic scan

### Static Analysis Query Endpoints
- `GET /api/v1/ast/scan/{scan_id}/summary` — Multi-language AST metrics & node counts
- `GET /api/v1/symbols/scan/{scan_id}/summary` — Scope tree symbols and resolution rates
- `GET /api/v1/call-graph/scan/{scan_id}/summary` — Interprocedural call edges & call sites
- `GET /api/v1/control-flow/scan/{scan_id}/summary` — CFG basic blocks & cyclomatic complexity
- `GET /api/v1/data-flow/scan/{scan_id}/metrics` — Def-use chains, live variables & dead stores
- `GET /api/v1/knowledge-graph/scan/{scan_id}/snapshot` — UCKG canonical nodes & semantic edges

### Logic, AI & Testing Endpoints
- `GET /api/v1/logic/scan/{scan_id}/findings` — Deterministic logic findings & vulnerabilities
- `POST /api/v1/ai/explain` — Grounded code explanations with strict citation auditing
- `GET /api/v1/qa/scan/{scan_id}/summary` — Risk-weighted coverage & equivalence partitions
- `GET /api/v1/test-engine/scan/{scan_id}/summary` — Synthesized unit tests & mutation scores
- `POST /api/v1/execution/run` — Sandboxed isolated test runner execution

### Quality, Release, Runtime & Predictive Endpoints
- `GET /api/v1/defects/scan/{scan_id}/summary` — Root cause analysis & flaky test clustering
- `GET /api/v1/repairs/scan/{scan_id}/candidates` — Synthesized candidate repair patches
- `GET /api/v1/quality/scan/{scan_id}/gates` — Quality gate evaluations (Pass / Warn / Block)
- `GET /api/v1/releases/scan/{scan_id}/readiness` — Go/No-Go release decision score & guardrails
- `GET /api/v1/runtime/scan/{scan_id}/metrics` — APM OTLP telemetry & EWMA anomaly alerts
- `GET /api/v1/predictions/scan/{scan_id}/forecast` — Defect failure probability & tech debt forecast

### Reporting & Download Endpoints
- `GET /api/v1/reports/scans/{scan_id}/download` — Download Master Scan Report (`?format=md|html|pdf`)
- `GET /api/v1/reports/phase{N}` — View raw Phase Report text
- `GET /api/v1/reports/phase{N}/download` — Download Phase Report (`?format=md|html|pdf`)

---

## 🖥️ Frontend Web Dashboard Features

The Next.js 14 Web Application provides a sleek, modern glassmorphic interface tailored for deep code inspection:

1. **Dashboard Home (`/dashboard`)**:
   - Executive portfolio view of all projects, repositories, recent scans, and aggregate quality health scores.
2. **Phase Explorer (`/projects/[projectId]/phases`)**:
   - Visual catalog of all 18 phases, implementation status, assertion metrics, and deep-dive technical cards.
3. **Master Scan Console (`/scans/[scanId]`)**:
   - **Download / View Reports Menu**: Preview reports in an interactive modal, open them in separate tabs, or export in Markdown/HTML.
   - **Tabbed Analysis Deck**:
     - *AST Structural View*: Interactive AST node hierarchy, class/function inspector, and syntax error panel.
     - *Scope & Symbols*: Lexical scope breadcrumb navigator and symbol reference binding table.
     - *Call Graph*: Interactive topology visualizer with caller/callee bidirectional navigation.
     - *Control Flow (CFG)*: Visual basic block diagram, branch decision indicators, and complexity gauges.
     - *Data Flow*: Def-use table, reaching definitions inspector, uninitialized read alerts.
     - *UCKG Knowledge Graph*: Multi-layer semantic node/edge browser with provenance line mapping.
     - *Logic & Vulnerabilities*: Filterable finding explorer by severity (Critical, High, Medium, Low) and verification proof state.
     - *AI Analyst (ACRE)*: Interactive query console with verified citation highlights and zero-hallucination guarantees.
     - *QA & Coverage*: Boundary condition matrix, equivalence partition cards, and untested path alarms.
     - *Test Engine*: Synthesized AAA unit test inspector with copy-to-clipboard functionality and test smell warnings.
     - *Execution Runner*: Real-time containerized sandbox console with memory/CPU monitors.
     - *Defects & Flakiness*: Root cause clusters, stack trace breakdown, and flakiness variance charts.
     - *AI Code Repair*: Candidate patch diff viewer with before/after syntax highlighting.
     - *Continuous Quality*: Configurable gate sliders and dynamic test impact runner.
     - *Release Readiness*: Visual Go / No-Go readiness speedometer and guardrail compliance checklists.
     - *Runtime APM*: Live OpenTelemetry APM timeline, latency percentile charts, and EWMA anomaly flags.
     - *Predictive Intelligence*: Churn vs complexity correlation scatter plots and failure risk forecasts.

---

## 🔒 Security & Deterministic Verification

- **Path Traversal Defense**: All input paths undergo strict canonicalization and root containment validation. Attempts to escape project boundaries via `../` or symlink loops are rejected immediately.
- **Zero Hallucination Guarantee**: All code analysis claims, metrics, and explanations are deterministically derived from ASTs, CFGs, and def-use chains. Generative AI outputs are validated against the UCKG graph before being presented.
- **Secret Redaction**: Embedded credentials, private keys, and API tokens are automatically sanitized in manifests, exports, and UI logs.
- **Sandbox Isolation**: Test execution runs in isolated container/subprocess environments with strict CPU time limits, memory caps, and process tree termination.

---

## 📜 License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for more information.
