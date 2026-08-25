"""Integration tests for Repositories and Scans API."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


pytestmark = pytest.mark.asyncio


class TestRepositoriesAPI:
    async def _create_project(self, client: AsyncClient, name: str = "Test Project") -> str:
        resp = await client.post("/api/v1/projects", json={"name": name})
        return resp.json()["id"]

    async def test_register_local_repository(self, client: AsyncClient, sample_repo):
        project_id = await self._create_project(client)
        response = await client.post(
            f"/api/v1/projects/{project_id}/repositories",
            json={
                "name": "Sample Repo",
                "source_type": "local_directory",
                "local_path": str(sample_repo),
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Sample Repo"
        assert data["source_type"] == "local_directory"
        assert data["local_path"] == str(sample_repo)
        assert data["project_id"] == project_id

    async def test_list_repositories(self, client: AsyncClient, sample_repo):
        project_id = await self._create_project(client, "Repos List Project")
        await client.post(
            f"/api/v1/projects/{project_id}/repositories",
            json={"name": "Repo 1", "source_type": "local_directory", "local_path": str(sample_repo)},
        )
        await client.post(
            f"/api/v1/projects/{project_id}/repositories",
            json={"name": "Repo 2", "source_type": "local_directory", "local_path": str(sample_repo)},
        )
        response = await client.get(f"/api/v1/projects/{project_id}/repositories")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

    async def test_get_repository_by_id(self, client: AsyncClient, sample_repo):
        project_id = await self._create_project(client)
        create_resp = await client.post(
            f"/api/v1/projects/{project_id}/repositories",
            json={"name": "My Repo", "source_type": "local_directory", "local_path": str(sample_repo)},
        )
        repo_id = create_resp.json()["id"]

        response = await client.get(f"/api/v1/repositories/{repo_id}")
        assert response.status_code == 200
        assert response.json()["id"] == repo_id

    async def test_repository_not_found(self, client: AsyncClient):
        response = await client.get("/api/v1/repositories/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    async def test_unsupported_source_type_rejected(self, client: AsyncClient):
        project_id = await self._create_project(client)
        response = await client.post(
            f"/api/v1/projects/{project_id}/repositories",
            json={
                "name": "GitHub Repo",
                "source_type": "github",
                "remote_url": "https://github.com/example/repo",
            },
        )
        # Should be rejected as unsupported in Phase 1
        assert response.status_code in (400, 422)


class TestScansAPI:
    async def _create_repo(self, client: AsyncClient, sample_repo) -> tuple[str, str]:
        proj_resp = await client.post("/api/v1/projects", json={"name": "Scan Test Project"})
        project_id = proj_resp.json()["id"]
        repo_resp = await client.post(
            f"/api/v1/projects/{project_id}/repositories",
            json={"name": "Scan Repo", "source_type": "local_directory", "local_path": str(sample_repo)},
        )
        return project_id, repo_resp.json()["id"]

    async def test_create_scan_returns_202(self, client: AsyncClient, sample_repo):
        _, repo_id = await self._create_repo(client, sample_repo)
        response = await client.post(f"/api/v1/repositories/{repo_id}/scans")
        assert response.status_code == 202
        data = response.json()
        assert "id" in data
        assert data["repository_id"] == repo_id
        assert data["status"] in ("queued", "running", "completed")

    async def test_get_scan_status(self, client: AsyncClient, sample_repo):
        _, repo_id = await self._create_repo(client, sample_repo)
        create_resp = await client.post(f"/api/v1/repositories/{repo_id}/scans")
        scan_id = create_resp.json()["id"]

        response = await client.get(f"/api/v1/scans/{scan_id}/status")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "progress" in data

    async def test_get_scan_not_found(self, client: AsyncClient):
        response = await client.get("/api/v1/scans/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    async def test_list_scans_by_repository(self, client: AsyncClient, sample_repo):
        _, repo_id = await self._create_repo(client, sample_repo)
        await client.post(f"/api/v1/repositories/{repo_id}/scans")
        response = await client.get(f"/api/v1/repositories/{repo_id}/scans")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1

    async def test_list_all_scans(self, client: AsyncClient, sample_repo):
        _, repo_id = await self._create_repo(client, sample_repo)
        await client.post(f"/api/v1/repositories/{repo_id}/scans")
        response = await client.get("/api/v1/scans")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1


    async def test_health_endpoint(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data
