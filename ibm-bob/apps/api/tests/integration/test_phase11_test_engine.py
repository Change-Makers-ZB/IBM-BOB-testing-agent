"""
Integration tests for Phase 11 Intelligent Test Engine endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_phase11_test_engine_summary(client: AsyncClient):
    resp = await client.get("/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/tests/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_artifacts" in data
    assert "quality_score" in data


@pytest.mark.asyncio
async def test_phase11_generate_unit_test(client: AsyncClient):
    resp = await client.post(
        "/api/v1/tests/generate/unit",
        json={
            "scan_id": "97041b42-c3da-4852-8860-dfef8ef22923",
            "target_name": "ASTParseStage",
            "test_type": "UNIT_TEST",
            "framework": "pytest",
            "language": "python",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["artifact_id"] is not None
    assert data["syntax_valid"] is True
    assert data["security_clean"] is True


@pytest.mark.asyncio
async def test_phase11_report_download(client: AsyncClient):
    resp = await client.get("/api/v1/reports/phase11/download")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/markdown")
