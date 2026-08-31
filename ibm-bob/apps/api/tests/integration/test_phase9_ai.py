"""
Integration tests for Phase 9 AI Code Reasoning Engine (ACRE) endpoints.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_phase9_ai_reason_endpoint(client: AsyncClient):
    resp = await client.post(
        "/api/v1/ai/reason",
        json={
            "scan_id": "97041b42-c3da-4852-8860-dfef8ef22923",
            "query": "Explain what this repository does",
            "scope": "repository",
            "mode": "EXPLAIN",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "response_id" in data
    assert "answer" in data
    assert data["certainty"] in ["PROVEN", "STRONGLY_SUPPORTED", "SUPPORTED", "POSSIBLE"]
    assert "citations" in data


@pytest.mark.asyncio
async def test_phase9_ai_explain_and_trace(client: AsyncClient):
    resp_explain = await client.post(
        "/api/v1/ai/explain",
        json={
            "scan_id": "97041b42-c3da-4852-8860-dfef8ef22923",
            "query": "Explain AST parse stage",
        },
    )
    assert resp_explain.status_code == 200

    resp_trace = await client.post(
        "/api/v1/ai/trace",
        json={
            "scan_id": "97041b42-c3da-4852-8860-dfef8ef22923",
            "query": "Trace input to output",
        },
    )
    assert resp_trace.status_code == 200
    data_trace = resp_trace.json()
    assert data_trace["mode"] == "TRACE"


@pytest.mark.asyncio
async def test_phase9_report_download(client: AsyncClient):
    resp = await client.get("/api/v1/reports/phase9/download")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/markdown")
