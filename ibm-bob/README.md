# IBM BOB — AI Software Logic Intelligence Engine

> Production-Grade, Evidence-Grounded AI Software Logic, Quality, Release, Production Runtime & Predictive Engineering Intelligence Platform.

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)]()
[![Phases](https://img.shields.io/badge/phases-1--18%20COMPLETE-blue.svg)]()
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)]()
[![Next.js](https://img.shields.io/badge/next.js-14.2-black)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

---

## 🚀 Overview

**IBM BOB** is a production-grade, end-to-end software intelligence engine. It combines compiler technology, static analysis, control and data flow graphs, zero-hallucination grounded AI reasoning, dynamic test execution, release decision engines, production runtime observability, and predictive risk forecasting across **18 comprehensive phases**.

---

## 🏛️ The 18 Intelligence Phases

| Phase | Engine | Description | Status |
| :--- | :--- | :--- | :---: |
| **Phase 1** | **Repository Ingestion** | Deterministic repository discovery, manifest catalog, & file hashing. | ✅ Complete |
| **Phase 2** | **Multi-Language AST/CST** | Tree-sitter static parsing across 14 programming & markup languages. | ✅ Complete |
| **Phase 3** | **Symbol Resolution** | Scope tree indexing, cross-module resolution, & reference binding. | ✅ Complete |
| **Phase 4** | **Call Graph Engine** | Static caller → callee invocation topologies & dispatch target metrics. | ✅ Complete |
| **Phase 5** | **Control Flow (CFG)** | Basic block branching, cyclomatic complexity, & loop detection. | ✅ Complete |
| **Phase 6** | **Static Data Flow** | Def-use chains, reaching definitions, & security taint analysis. | ✅ Complete |
| **Phase 7** | **Unified Knowledge Graph (UCKG)** | Graph-RAG topology combining AST, symbols, calls, & data flows. | ✅ Complete |
| **Phase 8** | **Logic & Vulnerability Engine** | Automated condition solving, dead code detection, & defect rules. | ✅ Complete |
| **Phase 9** | **AI Reasoning Engine (ACRE)** | Grounded LLM code explanation & evidence verification with zero hallucination. | ✅ Complete |
| **Phase 10** | **QA & Boundary Intelligence** | Requirement tracing, equivalence partitioning, & test gap analysis. | ✅ Complete |
| **Phase 11** | **Intelligent Test Generation** | Automated unit/integration test design, mock generation, & test data oracles. | ✅ Complete |
| **Phase 12** | **Secure Execution Engine** | Containerized test runner with resource isolation, memory limits, & coverage. | ✅ Complete |
| **Phase 13** | **Defect & Flakiness Engine** | Automated root cause analysis, defect categorization, & flaky test detection. | ✅ Complete |
| **Phase 14** | **AI Code Repair & Refactoring** | Automated patch generation, multi-candidate verification, & automated refactoring. | ✅ Complete |
| **Phase 15** | **Continuous Quality (CQI)** | Dynamic test selection, quality gate policies, & CI/CD pipeline scoring. | ✅ Complete |
| **Phase 16** | **Release Readiness Engine** | Go/No-Go release decision engine, risk scoring, & guardrail verification. | ✅ Complete |
| **Phase 17** | **Production Runtime Intelligence** | OTLP telemetry ingestion, anomaly detection, & incident correlation. | ✅ Complete |
| **Phase 18** | **Predictive Quality Intelligence** | Failure forecasting, regression risk scoring, & model governance (v1.18.0). | ✅ Complete |

---

## 💻 Tech Stack

- **Backend**: Python 3.12+, FastAPI, SQLAlchemy (Async SQLite/PostgreSQL), Alembic, Pydantic v2.
- **Frontend**: Next.js 14, React 18, TypeScript, TailwindCSS, Lucide Icons, Glassmorphic UI layout.
- **Static Analysis & Compilers**: Tree-sitter, PyCG, custom CFG basic-block & data-flow analysis.
- **AI & Graph**: Grounded RAG, Unified Code Knowledge Graph (UCKG), EWMA baselines, predictive risk models.

---

## ⚡ Quick Start

### 1. Prerequisites
- Python 3.12+
- Node.js 20+
- `uv` or `pip`

### 2. Backend Setup
```bash
cd apps/api
pip install -e .
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be available at: `http://localhost:8000/docs`

### 3. Frontend Setup
```bash
cd apps/web
npm install
npm run dev
```
Web Application will be available at: `http://localhost:3000`

---

## 🧪 Running Test Suites & Benchmarks

Run the complete test suite across all 18 phases:

```bash
# Run pytest unit & integration tests (230+ tests)
python -m pytest apps/api/tests -v

# Run individual E2E pipeline benchmarks:
python test_phase15_pipeline.py
python test_phase16_pipeline.py
python test_phase17_pipeline.py
python test_phase18_pipeline.py
```

---

## 📄 Downloadable Executive Reports

All 18 phase reports are available for direct download via the web application interface or REST API:

```
GET /api/v1/reports/phase/{phase_id}/download
```

Report files generated:
- `phase-1-report.md` through `phase-18-report.md`

---

## 🔒 Security & Privacy

- Environment credentials (`.env`, `.env.local`) are strictly excluded from repository tracking.
- Source code is analyzed staticaly without remote telemetry transmission.
- Secret redaction and PII masks are built into telemetry ingestion pipelines.

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.
