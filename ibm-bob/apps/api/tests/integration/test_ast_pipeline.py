"""Integration test for the Phase 2 AST pipeline and API endpoints."""

from pathlib import Path

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.models.repository import Repository
from app.services.scan_service import ScanService


@pytest.mark.asyncio
async def test_full_ast_pipeline_and_api(
    client: AsyncClient,
    db_session: AsyncSession,
    sample_repo: Path,
):
    # 1. Create Project
    project = Project(name="AST Test Project", description="Testing Phase 2 AST pipeline")
    db_session.add(project)
    await db_session.commit()

    # 2. Create Repository
    repo = Repository(
        project_id=str(project.id),
        name="sample-repo",
        source_type="local",
        local_path=str(sample_repo),
    )
    db_session.add(repo)
    await db_session.commit()

    # 3. Create and execute scan
    scan_service = ScanService(db_session)
    scan = await scan_service.create_scan(repo.id)
    await db_session.commit()
    scan_id = scan.id

    # Execute scan synchronously in test environment
    await scan_service.run_scan(scan_id)

    # Re-fetch scan status using a fresh session
    from app.config.database import AsyncSessionLocal
    async with AsyncSessionLocal() as fresh_session:
        fresh_service = ScanService(fresh_session)
        updated_scan = await fresh_service.get_scan(scan_id)
        assert updated_scan.status == "completed"
        assert updated_scan.current_stage == "logic_analysis"
        assert updated_scan.progress == 100

    # 4. Test GET /api/v1/scans/{scan_id}/ast/summary
    resp = await client.get(f"/api/v1/scans/{scan_id}/ast/summary")
    assert resp.status_code == 200
    summary = resp.json()
    assert summary["scan_id"] == str(scan_id)
    assert summary["parsed_files"] > 0
    assert summary["total_ast_nodes"] > 0
    assert summary["total_functions"] >= 0

    # 5. Test GET /api/v1/scans/{scan_id}/parser-status
    resp_status = await client.get(f"/api/v1/scans/{scan_id}/parser-status")
    assert resp_status.status_code == 200
    status_data = resp_status.json()
    assert len(status_data["items"]) > 0

    # Find a python file from scan to test file AST endpoints
    from app.repositories.file_repository import FileRepository
    async with AsyncSessionLocal() as fresh_session:
        file_repo = FileRepository(fresh_session)
        files = await file_repo.list_by_scan(scan_id)
        py_file = next((f for f in files if f.language == "Python"), None)
        assert py_file is not None
        py_file_id = py_file.id

    if py_file_id:
        # Test GET /api/v1/files/{file_id}/ast
        ast_resp = await client.get(f"/api/v1/files/{py_file_id}/ast")
        assert ast_resp.status_code == 200
        ast_json = ast_resp.json()
        assert ast_json["file_id"] == str(py_file.id)
        assert len(ast_json["nodes"]) > 0

        # Test GET /api/v1/files/{file_id}/entities
        ent_resp = await client.get(f"/api/v1/files/{py_file.id}/entities")
        assert ent_resp.status_code == 200
        ent_json = ent_resp.json()
        assert "items" in ent_json
        assert ent_json["total"] >= 0

        # Test GET /api/v1/files/{file_id}/diagnostics
        diag_resp = await client.get(f"/api/v1/files/{py_file.id}/diagnostics")
        assert diag_resp.status_code == 200
        diag_json = diag_resp.json()
        assert "items" in diag_json
