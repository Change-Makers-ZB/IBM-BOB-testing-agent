# IBM BOB — AI Software Logic Intelligence Engine

> Production-grade, evidence-grounded AI software logic, release quality, and test intelligence platform.

---

## 📋 Table of Contents
- [Project Overview](#-project-overview)
- [Prerequisites](#-prerequisites)
- [Quick Start Guide](#-quick-start-guide)
  - [1. Virtual Environment Setup (Python)](#1-virtual-environment-setup-python)
  - [2. Running the Backend API (FastAPI)](#2-running-the-backend-api-fastapi)
  - [3. Running the Frontend Web App (Next.js)](#3-running-the-frontend-web-app-nextjs)
- [Running Test Suites & Benchmarks](#-running-test-suites--benchmarks)
- [Project Directory Structure](#-project-directory-structure)
- [Useful Commands Cheat Sheet](#-useful-commands-cheat-sheet)

---

## 🚀 Project Overview

**IBM BOB** consists of two core components:
1. **Backend API (`ibm-bob/apps/api`)**: Python 3.12+ / FastAPI / SQLAlchemy / Tree-sitter / Pydantic v2 / SQLite (default async).
2. **Frontend UI (`ibm-bob/apps/web`)**: Next.js 14 / React 18 / TypeScript / Tailwind CSS / Lucide Icons.

---

## ⚙️ Prerequisites

- **Python**: 3.12+
- **Node.js**: 20+ (with `npm`)
- **Package Manager**: `uv` (recommended for ultra-fast installs) or standard `pip`

---

## 🛠️ Quick Start Guide

### 1. Virtual Environment Setup (Python)

From the project root directory (`IBM-BOB-testing-agent/`):

#### Using `uv` (Recommended - fast):
```powershell
# 1. Create a Python 3.12 virtual environment in .venv
uv venv .venv --python 3.12

# 2. Activate the virtual environment
# On Windows PowerShell:
.venv\Scripts\Activate.ps1

# On Windows CMD:
.venv\Scripts\activate.bat

# On Linux / macOS / Git Bash:
source .venv/bin/activate

# 3. Install backend dependencies (with dev & test tools)
uv pip install -e "ibm-bob/apps/api[dev]" psutil numpy
```

#### Using standard `python` & `pip`:
```powershell
# 1. Create virtual environment
python -m venv .venv

# 2. Activate virtual environment
.venv\Scripts\Activate.ps1

# 3. Install backend dependencies
pip install -e "ibm-bob/apps/api[dev]" psutil numpy
```

---

### 2. Running the Backend API (FastAPI)

```powershell
# Navigate to the API directory
cd ibm-bob/apps/api

# Run the Uvicorn development server (with hot-reload)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

> **Note:** If port `8000` is already in use by another application on your system, you can run on port `8005` (or any available port):
> ```powershell
> python -m uvicorn app.main:app --host 127.0.0.1 --port 8005 --reload
> ```

- **Interactive API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check Endpoint**: [http://localhost:8000/health](http://localhost:8000/health)
- **Readiness Probe**: [http://localhost:8000/ready](http://localhost:8000/ready)

---

### 3. Running the Frontend Web App (Next.js)

Open a new terminal window:

```powershell
# Navigate to the frontend directory
cd ibm-bob/apps/web

# Install npm packages (if not already installed)
npm install

# Start Next.js development server
npm run dev
```

- **Web Application URL**: [http://localhost:3000](http://localhost:3000)

---

## 🧪 Running Test Suites & Benchmarks

Make sure your virtual environment is activated (`.venv\Scripts\Activate.ps1`), then run:

### Run Unit Tests (188+ tests)
```powershell
pytest ibm-bob/apps/api/tests/unit -v
```

### Run Integration Tests (38+ tests)
```powershell
pytest ibm-bob/apps/api/tests/integration -v
```

### Run Full Test Suite
```powershell
pytest ibm-bob/apps/api/tests -v
```

### Run Individual Phase Pipeline Benchmarks
```powershell
python ibm-bob/test_phase12_pipeline.py
python ibm-bob/test_phase13_pipeline.py
python ibm-bob/test_phase14_pipeline.py
python ibm-bob/test_phase15_pipeline.py
python ibm-bob/test_phase16_pipeline.py
python ibm-bob/test_phase17_pipeline.py
python ibm-bob/test_phase18_pipeline.py
```

---

## 📁 Project Directory Structure

```
IBM-BOB-testing-agent/
├── .venv/                         # Python virtual environment
├── README.md                      # Root documentation & run instructions (this file)
└── ibm-bob/                       # Core IBM BOB workspace
    ├── apps/
    │   ├── api/                   # FastAPI Backend
    │   │   ├── app/               # Application logic (routes, models, analyzers)
    │   │   ├── tests/             # Unit and integration test suites
    │   │   └── pyproject.toml     # Backend dependencies and configuration
    │   └── web/                   # Next.js 14 Frontend
    │       ├── app/               # Next.js App Router pages
    │       ├── components/        # React UI components
    │       └── package.json       # Frontend dependencies and scripts
    ├── Makefile                   # Automation helper targets
    ├── test_phase*.py             # E2E pipeline benchmarks
    └── demo_phase*.py             # Phase interactive demos
```

---

## 📌 Useful Commands Cheat Sheet

| Action | Command | Working Directory |
| :--- | :--- | :--- |
| **Activate Virtual Environment** | `.venv\Scripts\Activate.ps1` | Root |
| **Start Backend API** | `python -m uvicorn app.main:app --reload` | `ibm-bob/apps/api` |
| **Start Frontend** | `npm run dev` | `ibm-bob/apps/web` |
| **Build Frontend** | `npm run build` | `ibm-bob/apps/web` |
| **Run Unit Tests** | `pytest tests/unit -v` | `ibm-bob/apps/api` |
| **Lint Backend** | `ruff check app/ tests/` | `ibm-bob/apps/api` |
