# IBM BOB — Architecture Overview

## System Description

IBM BOB (AI Software Logic Intelligence Engine) is a production-grade platform for deep analysis
of software repositories. It combines compiler/program-analysis technology with AI reasoning to
understand code structure, logic, security, and testability.

## Architecture Layers

```
┌─────────────────────┐
│      IBM BOB        │
│ Software Intelligence│
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│   Repository Engine  │  Phase 1 ✅
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│  Parser / AST Engine │  Phase 2
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     ▼           ▼
Symbol Graph   Call Graph   CFG
     └─────┬─────┘
           ▼
    Data Flow Engine
           │
           ▼
  Code Knowledge Graph
           │
    ┌──────┼──────┐
    ▼      ▼      ▼
Logic  Security   QA
Engine  Engine   Engine
           │
           ▼
   AI Reasoning Engine
```

## Phase 1 Components (Implemented)

### Repository Ingestion Pipeline

```
LocalDirectorySource
     │
     ▼
RepositoryIngestionService
     │
     ├── ExclusionEngine     — filters excluded paths
     ├── LanguageDetector    — detects programming language
     ├── FileClassifier      — SOURCE/TEST/CONFIG/DOC/...
     ├── LineCounter         — counts lines
     ├── SHA256Hasher        — content hash
     └── ManifestBuilder     — produces RepositoryManifest
```

### API Layer

```
Routes → Services → Repositories → SQLAlchemy → PostgreSQL
```

### Database Schema

```
Project (1) ──► (N) Repository (1) ──► (N) Scan
                                            │
                              (1) ──► (N) AnalysisJob
                              (1) ──► (N) FileRecord
```

## Technology Stack

| Concern | Technology |
|---|---|
| Backend framework | FastAPI 0.111+ |
| ORM | SQLAlchemy 2.x async |
| Migrations | Alembic |
| Relational DB | PostgreSQL 16 |
| Graph DB (Phase 6+) | Neo4j 5 |
| Vector DB (Phase 9+) | Qdrant |
| Cache (Phase 9+) | Redis |
| Frontend | Next.js 14 |
| Styling | Tailwind CSS |
| Containerization | Docker Compose |

## Security Design

- Repository code is NEVER executed during any analysis phase
- All paths validated against repository root before filesystem access
- Symlinks checked for containment within repository root
- Configurable limits on file size, repository size, file count, depth
- All limits enforced in `app/common/security.py` and `RepositoryIngestionService`
- Secrets never logged
- Stack traces never exposed to API clients

## Extensibility Points

- **Language detection**: Add `LanguageDefinition` and register with `LanguageRegistry`
- **File classification**: Add rules to `FileClassifier`
- **Exclusion rules**: Add `ExclusionRule` to `ExclusionPolicy`
- **Repository sources**: Implement `RepositorySource` abstract class
- **Pipeline stages**: Add `ScanStage` enum values and stage handlers
