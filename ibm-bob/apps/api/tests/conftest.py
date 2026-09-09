"""
Test configuration and shared fixtures.

Uses an in-memory SQLite database via aiosqlite for fast, isolated tests.
No external services required for unit or integration tests.

SQLite notes:
- UUID columns stored as String (SQLite has no native UUID)
- JSONB columns stored as Text (SQLite has no JSON type)
- The models use postgresql.UUID / JSONB; SQLite ignores the pg-specific type
  and falls back to String/Text automatically via SQLAlchemy type coercion.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# ---------------------------------------------------------------------------
# Set test environment BEFORE any app imports so lru_cache picks up test values
# ---------------------------------------------------------------------------
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_ibmbob.db"
os.environ["APP_ENV"] = "test"
os.environ["APP_DEBUG"] = "false"
os.environ["APP_SECRET_KEY"] = "test_secret_key_32chars_long_xxx"
os.environ["CORS_ORIGINS"] = "http://localhost:3000"

# Clear the settings cache so it picks up our env overrides
from app.config import settings as settings_module  # noqa: E402

settings_module.get_settings.cache_clear()

from app.config.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402

TEST_DB_PATH = Path("test_ibmbob.db")
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_ibmbob.db"


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create an async SQLite engine for the test session."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    try:
        TEST_DB_PATH.unlink(missing_ok=True)
    except (PermissionError, OSError):
        pass  # Windows may still hold a file handle; the tmp file is harmless


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncSession:
    """Provide a test session that rolls back after each test."""
    session_factory = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """HTTP test client with DB dependency overridden to the test session."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        try:
            yield db_session
            await db_session.commit()  # commit so the same test can read back its own writes
        except Exception:
            await db_session.rollback()
            raise

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
    await db_session.rollback()  # rollback after the full test to isolate from other tests


@pytest.fixture
def sample_repo(tmp_path: Path) -> Path:
    """Create a realistic sample repository structure for ingestion tests.

    Directory layout:
        backend/              → Python SOURCE files
        backend/models/       → More Python SOURCE
        frontend/src/         → TypeScript SOURCE
        tests/                → TEST files
        pyproject.toml        → CONFIGURATION
        .env.example          → CONFIGURATION
        README.md             → DOCUMENTATION
        node_modules/         → EXCLUDED (DEPENDENCY)
        dist/                 → EXCLUDED (GENERATED)
        backend/__pycache__/  → EXCLUDED
    """
    # --- Source: Python backend ---
    backend = tmp_path / "backend"
    backend.mkdir()
    (backend / "main.py").write_text("def main():\n    print('hello')\n")
    (backend / "utils.py").write_text("def helper():\n    return True\n")
    models_dir = backend / "models"
    models_dir.mkdir()
    (models_dir / "user.py").write_text("class User:\n    pass\n")

    # --- Source: TypeScript frontend ---
    frontend_src = tmp_path / "frontend" / "src"
    frontend_src.mkdir(parents=True)
    (frontend_src / "App.tsx").write_text("export default function App() { return <div/>; }\n")
    (frontend_src / "index.ts").write_text("export * from './App';\n")

    # --- Tests ---
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_main.py").write_text("def test_main(): assert True\n")
    (tests / "test_utils.py").write_text("def test_helper(): assert True\n")

    # --- Config ---
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'sample'\nversion = '1.0.0'\n")
    (tmp_path / ".env.example").write_text("SECRET=changeme\nDATABASE_URL=postgresql://localhost/db\n")

    # --- Docs ---
    (tmp_path / "README.md").write_text("# Sample Project\n\nThis is a sample.\n")

    # --- Excluded: node_modules ---
    nm = tmp_path / "node_modules"
    nm.mkdir()
    (nm / "some_package.js").write_text("module.exports = {};\n")

    # --- Excluded: dist ---
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "bundle.js").write_text("(function(){})()\n")

    # --- Excluded: __pycache__ ---
    pycache = backend / "__pycache__"
    pycache.mkdir()
    (pycache / "main.cpython-312.pyc").write_bytes(b"\x00\x01\x02\x03" * 10)

    return tmp_path
