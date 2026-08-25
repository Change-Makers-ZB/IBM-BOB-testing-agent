"""Integration tests for Projects API."""

from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import AsyncClient


pytestmark = pytest.mark.asyncio


class TestProjectsAPI:
    async def test_create_project(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/projects",
            json={"name": "Test Project", "description": "A test project"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Project"
        assert data["description"] == "A test project"
        assert "id" in data
        assert "created_at" in data

    async def test_create_project_minimal(self, client: AsyncClient):
        response = await client.post("/api/v1/projects", json={"name": "Minimal Project"})
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Minimal Project"
        assert data["description"] is None

    async def test_create_project_invalid_name_empty(self, client: AsyncClient):
        response = await client.post("/api/v1/projects", json={"name": ""})
        assert response.status_code == 422

    async def test_list_projects(self, client: AsyncClient):
        # Create two projects
        await client.post("/api/v1/projects", json={"name": "Project A"})
        await client.post("/api/v1/projects", json={"name": "Project B"})

        response = await client.get("/api/v1/projects")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert data["total"] >= 2

    async def test_get_project_by_id(self, client: AsyncClient):
        create_resp = await client.post("/api/v1/projects", json={"name": "Get By ID"})
        project_id = create_resp.json()["id"]

        response = await client.get(f"/api/v1/projects/{project_id}")
        assert response.status_code == 200
        assert response.json()["id"] == project_id

    async def test_get_nonexistent_project_returns_404(self, client: AsyncClient):
        response = await client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    async def test_update_project(self, client: AsyncClient):
        create_resp = await client.post("/api/v1/projects", json={"name": "Original Name"})
        project_id = create_resp.json()["id"]

        response = await client.put(
            f"/api/v1/projects/{project_id}",
            json={"name": "Updated Name"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"

    async def test_delete_project(self, client: AsyncClient):
        create_resp = await client.post("/api/v1/projects", json={"name": "To Delete"})
        project_id = create_resp.json()["id"]

        delete_resp = await client.delete(f"/api/v1/projects/{project_id}")
        assert delete_resp.status_code == 204

        get_resp = await client.get(f"/api/v1/projects/{project_id}")
        assert get_resp.status_code == 404
