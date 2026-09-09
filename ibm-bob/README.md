# IBM BOB — AI Software Logic & QA Intelligence Engine

> Production-Grade, Evidence-Grounded AI Software Logic, Quality, Release, Production Runtime & Predictive Engineering Intelligence Platform across 18 Architectural Phases.

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Phases](https://img.shields.io/badge/phases-1--18%20COMPLETE-blue.svg)]()
[![Backend](https://img.shields.io/badge/backend-Python%203.12%2B%20%7C%20FastAPI-blue)]()
[![Frontend](https://img.shields.io/badge/frontend-Next.js%2014%20%7C%20React%2018-black)]()
[![Tests](https://img.shields.io/badge/tests-328%20PASSED-brightgreen.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

---

## 📌 Executive Summary

**IBM BOB** is an enterprise-grade, end-to-end software intelligence engine. It unifies compiler technology, Tree-sitter multi-language AST/CST parsing, scope-tree symbol resolution, interprocedural call graph construction, control flow graph (CFG) basic block analysis, static data flow def-use taint tracking, Unified Code Knowledge Graph (UCKG) Graph-RAG topology, zero-hallucination grounded AI reasoning, dynamic test execution, release decision guardrails, production runtime telemetry, and predictive risk forecasting.

---

## 🏛️ Comprehensive 18-Phase Architecture Roadmap

```mermaid
flowchart TD
    subgraph CoreStatic["Phases 1–7: Code Intelligence & Static Parsing"]
        P1["P01: Repository Ingestion"] --> P2["P02: Multi-Language AST/CST"]
        P2 --> P3["P03: Symbol Scope Resolution"]
        P3 --> P4["P04: Call Graph Topologies"]
        P4 --> P5["P05: Control Flow Graphs (CFG)"]
        P5 --> P6["P06: Static Data Flow & Taint"]
        P6 --> P7["P07: Unified Knowledge Graph (UCKG)"]
    end

    subgraph LogicAI["Phases 8–9: Logic & AI Reasoning"]
        P7 --> P8["P8: Logic & Defect Engine"]
        P8 --> P9["P9: AI Reasoning Engine (ACRE)"]
    end

    subgraph QATesting["Phases 10–12: Dynamic QA & Test Execution"]
        P9 --> P10["P10: QA & Boundary Intelligence"]
        P10 --> P11["P11: Intelligent Test Generation"]
        P11 --> P12["P12: Secure Execution Runner"]
    end

    subgraph RepairRelease["Phases 13–18: Quality, Release & Predictive Operations"]
        P12 --> P13["P13: Defect & Flakiness Engine"]
        P13 --> P14["P14: AI Code Repair & Refactoring"]
        P14 --> P15["P15: Continuous Quality Gates"]
        P15 --> P16["P16: Release Readiness Guardrails"]
        P16 --> P17["P17: Runtime Telemetry & OTLP"]
        P17 --> P18["P18: Predictive Quality Intelligence"]
    end
```

### Phase Details

| Phase | Engine | Primary Function & Analysis Capabilities | Status |
| :--- | :--- | :--- | :---: |
| **Phase 01** | **Repository Ingestion** | Polyglot language distribution, file hashing (SHA-256), path security validation, and secret redaction. | ✅ Active |
| **Phase 02** | **Multi-Language AST/CST** | Tree-sitter static parsing across Python, TypeScript, JavaScript, Go, Java, C++, C#, SQL, HTML, CSS, JSON, YAML, & Markdown. | ✅ Active |
| **Phase 03** | **Symbol Resolution** | Scope tree indexing, cross-module import resolution, reference binding, and symbol table generation. | ✅ Active |
| **Phase 04** | **Call Graph Engine** | Static caller → callee invocation topologies, virtual method dispatch, and indirect call detection. | ✅ Active |
| **Phase 05** | **Control Flow (CFG)** | Basic block decomposition, branch decision analysis, loop detection, and cyclomatic complexity scoring. | ✅ Active |
| **Phase 06** | **Static Data Flow** | Def-use chains, reaching definitions, live variable analysis, parameter/return flows, and dead store detection. | ✅ Active |
| **Phase 07** | **Unified Knowledge Graph (UCKG)** | Graph-RAG topology combining AST, symbols, calls, & data flows with canonical entity registries. | ✅ Active |
| **Phase 08** | **Logic & Vulnerability Engine** | Automated condition solving, subsumption detection, dead code rules, and defect classification. | ✅ Active |
| **Phase 09** | **AI Reasoning Engine (ACRE)** | Grounded LLM code explanation, claims verification audit, and zero-hallucination evidence checking. | ✅ Active |
| **Phase 10** | **QA & Boundary Intelligence** | Requirement tracing, equivalence partitioning, boundary condition generation, and risk scoring matrices. | ✅ Active |
| **Phase 11** | **Intelligent Test Generation** | Automated unit/integration test design, mock setup generation, boundary assertion logic, and test data oracles. | ✅ Active |
| **Phase 12** | **Secure Execution Engine** | Containerized test runner with resource limits (RAM/CPU), coverage computation, and isolated execution. | ✅ Active |
| **Phase 13** | **Defect & Flakiness Engine** | Automated root cause analysis, stack trace categorization, and flaky test detection via statistical execution history. | ✅ Active |
| **Phase 14** | **AI Code Repair & Refactoring** | Automated patch generation, multi-candidate patch validation, regression verification, and refactoring recipes. | ✅ Active |
| **Phase 15** | **Continuous Quality (CQI)** | Dynamic test selection, quality gate policies, CI/CD pipeline scoring, and build gate enforcement. | ✅ Active |
| **Phase 16** | **Release Readiness Engine** | Go/No-Go release decision engine, composite release risk scoring, and guardrail compliance verification. | ✅ Active |
| **Phase 17** | **Production Runtime Intelligence** | OTLP telemetry ingestion, APM metric correlation, anomaly detection (EWMA), and incident classification. | ✅ Active |
| **Phase 18** | **Predictive Quality Intelligence** | Failure forecasting, regression risk probability scoring, model governance, and proactive alert triggers. | ✅ Active |

---

## 🛠️ Polyglot Language & Grammar Support

IBM BOB features level-1 and level-2 Tree-sitter & AST parsers supporting the following languages:

- **Primary Languages**: Python, TypeScript, JavaScript, Go, Java, C++, C#
- **Data & Query**: SQL (PostgreSQL, MySQL, SQLite, ANSI SQL via SQLGlot)
- **Markup & Styling**: HTML5, CSS3
- **Configuration & Docs**: JSON, YAML, Markdown

---

## 💻 Tech Stack & Architecture

### Backend (`apps/api`)
- **Language**: Python 3.12+
- **Framework**: FastAPI (Async ASGI)
- **Database & ORM**: SQLite / PostgreSQL with Async SQLAlchemy 2.0 & Alembic migrations
- **Parsers & Compilers**: Tree-sitter, PyCG, custom CFG/Data-Flow engines
- **Validation**: Pydantic v2, `pydantic-settings`
- **Testing**: Pytest, `pytest-asyncio`, `pytest-cov` (328 tests passing)

### Frontend (`apps/web`)
- **Framework**: Next.js 14 (App Router)
- **UI Library**: React 18, TypeScript, TailwindCSS
- **Design Aesthetic**: Modern glassmorphic dark theme, responsive grid layouts, custom interactive charts
- **Icons**: Lucide React

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.12 or higher
- Node.js 20+ and `npm`

### 2. Backend Setup
```bash
cd apps/api

# Install dependencies in editable mode
pip install -e .

# Start the FastAPI server on port 8000
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- **API Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Health Check**: `http://localhost:8000/api/v1/health`

### 3. Frontend Setup
```bash
cd apps/web

# Install npm packages
npm install

# Launch Next.js development server
npm run dev
```
- **Web Dashboard**: [http://localhost:3000](http://localhost:3000)

---

## 🧪 Running Tests & Diagnostics

### Run Backend Pytest Suite
```bash
cd apps/api
python -m pytest tests/ -v
```
> **Current Status**: `328 passed in 17.7s` (100% pass rate).

### Run Frontend Typecheck
```bash
cd apps/web
npx tsc --noEmit
```
> **Current Status**: `0 errors`.

---

## 📄 Downloadable Executive Reports

IBM BOB provides multi-format downloadable reports (PDF, HTML, Markdown) for all 18 phases:
- **Master Scan Report**: Available directly on scan details page `http://localhost:3000/scans/[scanId]` via **Download PDF Report**.
- **Phase Reports (P01–P18)**: Generated in `apps/api/app/reports/` and downloadable via REST API endpoint:
  ```http
  GET /api/v1/reports/phase/{phase_id}/download
  ```

---

## 🔒 Security & Policy

- **Path Security**: Input paths are validated against path traversal attacks.
- **Secret Redaction**: Credentials, API keys, and sensitive tokens are automatically masked in reports and telemetry data.
- **Environment Isolation**: Database credentials and secrets are managed via standard `.env` variables.

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.
