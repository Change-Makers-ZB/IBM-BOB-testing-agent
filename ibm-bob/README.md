# IBM BOB — AI Software Logic Intelligence Engine

> Production-grade AI-powered Software Logic Intelligence and QA Analysis Platform.

## What Is IBM BOB?

IBM BOB is a multi-phase software analysis platform that ingests entire repositories and builds
a deep, deterministic understanding of the code before applying AI reasoning. Unlike simple LLM
wrappers, IBM BOB combines:

- **Compiler/program-analysis technology** — AST/CST parsing, symbol resolution
- **Graph intelligence** — Symbol graph, call graph, CFG, data flow
- **Vector retrieval** — Code-semantic search
- **LLM reasoning** — Applied only where deterministic analysis is insufficient
- **QA intelligence** — Automatic test case generation and risk detection

**Phase 1 Status: ✅ COMPLETE** — Repository ingestion pipeline operational.

## Architecture

```
┌─────────────────────┐
│      IBM BOB        │
│ Software Intelligence│
└──────────┬──────────┘
           │
  ┌────────▼────────┐
  │ Repository Engine│  ← Phase 1 (active)
  └────────┬────────┘
           │
  ┌────────▼────────┐
  │  AST / CST      │  ← Phase 2
  │  Parser Engine  │
  └────────┬────────┘
           ...
```

See [docs/architecture/overview.md](docs/architecture/overview.md) for the full architecture.

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- Docker + Docker Compose

### 1. Clone and configure

```bash
git clone <repo>
cd ibm-bob
cp .env.example .env
# Edit .env if needed (defaults work for local development)
```

### 2. Start infrastructure

```bash
docker compose up -d postgres redis
```

### 3. Run database migrations

```bash
cd apps/api
pip install -e ".[dev]"
alembic upgrade head
```

### 4. Start the API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Start the frontend

```bash
cd apps/web
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) and [http://localhost:8000/api/docs](http://localhost:8000/api/docs).

## Full Docker Stack

```bash
# Copy env
cp .env.example .env

# Start everything
docker compose up -d

# Run migrations
docker compose exec api alembic upgrade head
```

Services:
| Service | URL |
|---|---|
| API | http://localhost:8000 |
| API Docs | http://localhost:8000/api/docs |
| Web UI | http://localhost:3000 |
| Neo4j Browser | http://localhost:7474 |
| Qdrant | http://localhost:6333 |

## API

### Projects
```
POST   /api/v1/projects
GET    /api/v1/projects
GET    /api/v1/projects/{project_id}
PUT    /api/v1/projects/{project_id}
DELETE /api/v1/projects/{project_id}
```

### Repositories
```
POST /api/v1/projects/{project_id}/repositories
GET  /api/v1/projects/{project_id}/repositories
GET  /api/v1/repositories/{repository_id}
```

### Scans
```
POST /api/v1/repositories/{repository_id}/scans
GET  /api/v1/scans/{scan_id}
GET  /api/v1/scans/{scan_id}/status
GET  /api/v1/scans/{scan_id}/manifest
```

### Health
```
GET /health
GET /ready
```

## End-to-End Example

```bash
# 1. Create a project
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"name": "My App", "description": "Application analysis"}'
# → {"id": "PROJECT_ID", ...}

# 2. Register a repository
curl -X POST http://localhost:8000/api/v1/projects/PROJECT_ID/repositories \
  -H "Content-Type: application/json" \
  -d '{"name": "My Repo", "source_type": "local_directory", "local_path": "/path/to/repo"}'
# → {"id": "REPO_ID", ...}

# 3. Start a scan
curl -X POST http://localhost:8000/api/v1/repositories/REPO_ID/scans
# → {"id": "SCAN_ID", "status": "queued", ...}

# 4. Check status
curl http://localhost:8000/api/v1/scans/SCAN_ID/status
# → {"status": "completed", "progress": 100, ...}

# 5. Get manifest
curl http://localhost:8000/api/v1/scans/SCAN_ID/manifest
# → {"total_files": 42, "languages": [...], ...}
```

## Testing

```bash
cd apps/api
pytest tests/ -v --tb=short
```

## Supported Languages (Phase 1)

| Language | Extensions | Parser (Phase 2) |
|---|---|---|
| Python | .py, .pyi | ✅ Available |
| TypeScript | .ts, .tsx | ✅ Available |
| JavaScript | .js, .jsx | ✅ Available |
| Java | .java | ✅ Available |
| C# | .cs | ✅ Available |
| Go | .go | ✅ Available |
| C++ | .cpp, .c, .h | ✅ Available |
| Dart | .dart | ✅ Available |
| HTML | .html | ✅ Available |
| CSS | .css, .scss | ✅ Available |
| JSON | .json | — |
| YAML | .yaml, .yml | — |
| SQL | .sql | — |
| Markdown | .md | — |

## Security

- Repository code is **NEVER executed** during analysis
- All paths are validated against the repository root before access
- Configurable limits on file size, repository size, file count, and depth
- Secrets are never logged
- Stack traces are never exposed to API clients

## Current Limitations (Phase 1)

- Only `local_directory` source type supported (no Git/GitHub/ZIP)
- No AST parsing (Phase 2)
- No symbol/dependency/call graph (Phase 3–6)
- No AI reasoning (Phase 8)
- No distributed workers (Phase 15)
- Scans run as FastAPI background tasks (not distributed)

## Roadmap

See [PHASES 2–18](docs/architecture/overview.md) for the full roadmap covering:
AST parsing → Symbol indexing → Dependency graph → Call graph → CFG → Data flow →
Logic risk engine → AI reasoning → Graph-RAG → Test generation → Runtime analysis →
Security intelligence → QA intelligence → Distributed scanning → Enterprise features

## License

MIT — see [LICENSE](LICENSE)


shortcut access 

frontend = cd "d:\Dhanush\OWN PROJECT\IBM BOB testing agent\ibm-bob\apps\web"
cmd /c npm run dev

backend = cd "d:\Dhanush\OWN PROJECT\IBM BOB testing agent\ibm-bob\apps\api"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

