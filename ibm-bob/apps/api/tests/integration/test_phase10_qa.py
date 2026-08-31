"""
Integration tests for Phase 10 QA Intelligence Engine endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_phase10_qa_summary_endpoint(client: AsyncClient):
    resp = await client.get("/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/qa/summary")
    if resp.status_code != 200:
        print("SUMMARY ERROR:", resp.status_code, resp.text)
    assert resp.status_code == 200
    data = resp.json()
    assert "total_requirements" in data
    assert "total_gaps" in data
    assert "requirement_coverage_pct" in data


@pytest.mark.asyncio
async def test_phase10_qa_sub_endpoints(client: AsyncClient):
    endpoints = [
        "/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/qa/risks",
        "/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/qa/test-gaps",
        "/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/qa/requirements",
        "/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/qa/tests",
        "/api/v1/scans/97041b42-c3da-4852-8860-dfef8ef22923/qa/regression",
    ]
    for ep in endpoints:
        res = await client.get(ep)
        assert res.status_code == 200
        assert isinstance(res.json(), list)


@pytest.mark.asyncio
async def test_phase10_ai_scenario_generate(client: AsyncClient):
    res = await client.post(
        "/api/v1/qa/scenarios/generate",
        json={
            "scan_id": "97041b42-c3da-4852-8860-dfef8ef22923",
            "target_name": "ASTParseStage",
            "requirement_title": "AST Parse Stage Contract",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["title"] is not None
    assert data["status"] == "DRAFT"


@pytest.mark.asyncio
async def test_phase10_report_download(client: AsyncClient):
    resp = await client.get("/api/v1/reports/phase10/download")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/markdown")
