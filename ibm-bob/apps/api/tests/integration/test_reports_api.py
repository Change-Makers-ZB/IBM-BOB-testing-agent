"""
Integration tests for Phase Reports API Endpoints (Phase 5 & Phase 6).
"""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


class TestReportsAPI:
    async def test_phase1_report_endpoints(self, client: AsyncClient):
        res_text = await client.get("/api/v1/reports/phase1")
        assert res_text.status_code == 200
        assert "Phase 1" in res_text.text

        res_dl = await client.get("/api/v1/reports/phase1/download")
        assert res_dl.status_code == 200
        assert "phase-1-report.md" in res_dl.headers.get("content-disposition", "")

    async def test_phase2_report_endpoints(self, client: AsyncClient):
        res_text = await client.get("/api/v1/reports/phase2")
        assert res_text.status_code == 200
        assert "Phase 2" in res_text.text

        res_dl = await client.get("/api/v1/reports/phase2/download")
        assert res_dl.status_code == 200
        assert "phase-2-report.md" in res_dl.headers.get("content-disposition", "")

    async def test_phase3_report_endpoints(self, client: AsyncClient):
        res_text = await client.get("/api/v1/reports/phase3")
        assert res_text.status_code == 200
        assert "Phase 3" in res_text.text

        res_dl = await client.get("/api/v1/reports/phase3/download")
        assert res_dl.status_code == 200
        assert "phase-3-report.md" in res_dl.headers.get("content-disposition", "")

    async def test_phase4_report_endpoints(self, client: AsyncClient):
        res_text = await client.get("/api/v1/reports/phase4")
        assert res_text.status_code == 200
        assert "Phase 4" in res_text.text

        res_dl = await client.get("/api/v1/reports/phase4/download")
        assert res_dl.status_code == 200
        assert "phase-4-report.md" in res_dl.headers.get("content-disposition", "")

    async def test_phase5_report_endpoints(self, client: AsyncClient):
        # 1. Test GET /api/v1/reports/phase5
        res_text = await client.get("/api/v1/reports/phase5")
        assert res_text.status_code == 200
        assert "Phase 5" in res_text.text

        # 2. Test GET /api/v1/reports/phase5/download
        res_dl = await client.get("/api/v1/reports/phase5/download")
        assert res_dl.status_code == 200
        assert "phase-5-report.md" in res_dl.headers.get("content-disposition", "")

    async def test_phase6_report_endpoints(self, client: AsyncClient):
        # 1. Test GET /api/v1/reports/phase6
        res_text = await client.get("/api/v1/reports/phase6")
        assert res_text.status_code == 200
        assert "Phase 6" in res_text.text

        # 2. Test GET /api/v1/reports/phase6/download
        res_dl = await client.get("/api/v1/reports/phase6/download")
        assert res_dl.status_code == 200
        assert "phase-6-report.md" in res_dl.headers.get("content-disposition", "")

    async def test_download_scan_markdown_report(self, client: AsyncClient, sample_repo):
        # 1. Non-existent scan should return 404
        non_existent_id = "00000000-0000-0000-0000-000000000000"
        res_404 = await client.get(f"/api/v1/reports/scans/{non_existent_id}/download")
        assert res_404.status_code == 404

        # 2. Create a project, repository, and scan to test valid markdown export
        proj_res = await client.post("/api/v1/projects", json={"name": "Report Test Project"})
        assert proj_res.status_code == 201
        proj_id = proj_res.json()["id"]

        repo_res = await client.post(
            f"/api/v1/projects/{proj_id}/repositories",
            json={"name": "Report Repo", "source_type": "local_directory", "local_path": str(sample_repo)},
        )
        assert repo_res.status_code == 201
        repo_id = repo_res.json()["id"]

        scan_res = await client.post(
            f"/api/v1/repositories/{repo_id}/scans",
        )
        assert scan_res.status_code == 202
        scan_id = scan_res.json()["id"]

        # 3. Download master report for scan
        res_md = await client.get(f"/api/v1/reports/scans/{scan_id}/download")
        assert res_md.status_code == 200
        assert "text/markdown" in res_md.headers.get("content-type", "")
        assert "Master Scan Analysis Report" in res_md.text
        assert scan_id in res_md.text
