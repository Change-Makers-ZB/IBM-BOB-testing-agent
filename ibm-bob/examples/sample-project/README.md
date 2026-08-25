# Sample Project

This is the example repository used to verify IBM BOB's Phase 1 ingestion pipeline.

## Structure

```
sample-project/
├── backend/          # Python FastAPI source code
│   ├── main.py
│   └── services/
│       └── auth.py
├── frontend/         # TypeScript/React source code
│   └── src/
│       └── App.tsx
├── tests/            # Test files (detected as TEST classification)
│   └── test_main.py
├── config/           # Configuration files
│   └── settings.yaml
└── docs/             # Documentation
    └── README.md
```

## Expected IBM BOB Analysis Results

| Classification | Files |
|---|---|
| SOURCE | `backend/main.py`, `backend/services/auth.py`, `frontend/src/App.tsx` |
| TEST | `tests/test_main.py` |
| CONFIGURATION | `config/settings.yaml` |
| DOCUMENTATION | `docs/README.md`, `README.md` |

## Languages Expected

- Python (backend)
- TypeScript (frontend)
- YAML (config)
- Markdown (docs)
