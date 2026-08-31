"""
Integration test suite for Knowledge Graph REST API endpoints.
"""

import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project import Project
from app.models.repository import Repository
from app.models.scan import Scan, ScanStage, ScanStatus
from app.analysis.uckg.builder import KnowledgeGraphBuilder


@pytest.mark.asyncio
async def test_knowledge_graph_api_endpoints(client: AsyncClient, db_session: AsyncSession):
    # Setup test scan with UCKG graph
    proj = Project(name="Test Project")
    db_session.add(proj)
    await db_session.flush()

    repo = Repository(project_id=proj.id, name="test-repo", local_path=".")
    db_session.add(repo)
    await db_session.flush()

    scan = Scan(repository_id=repo.id, status=ScanStatus.COMPLETED.value, current_stage=ScanStage.KNOWLEDGE_GRAPH.value)
    db_session.add(scan)
    await db_session.commit()

    # Build UCKG
    builder = KnowledgeGraphBuilder(db_session, scan.id, repo.id, proj.id)
    snapshot = await builder.build()

    # Test GET summary
    res_summary = await client.get(f"/api/v1/scans/{scan.id}/knowledge-graph/summary")
    assert res_summary.status_code == 200
    data_sum = res_summary.json()
    assert data_sum["scan_id"] == str(scan.id)
    assert data_sum["snapshot"]["node_count"] >= 1

    # Test GET nodes
    res_nodes = await client.get(f"/api/v1/scans/{scan.id}/knowledge-graph/nodes")
    assert res_nodes.status_code == 200
    data_nodes = res_nodes.json()
    assert "items" in data_nodes
    assert data_nodes["total"] >= 1

    # Test GET edges
    res_edges = await client.get(f"/api/v1/scans/{scan.id}/knowledge-graph/edges")
    assert res_edges.status_code == 200
    data_edges = res_edges.json()
    assert "items" in data_edges

    # Test GET integrity
    res_integ = await client.get(f"/api/v1/scans/{scan.id}/knowledge-graph/integrity")
    assert res_integ.status_code == 200
    data_integ = res_integ.json()
    assert data_integ["provenance_completeness"] == 100.0

    # Test GET node by ID
    first_node_id = data_nodes["items"][0]["id"]
    res_node = await client.get(f"/api/v1/knowledge-graph/nodes/{first_node_id}")
    assert res_node.status_code == 200
    assert res_node.json()["id"] == first_node_id

    # Test GET neighbors
    res_nbr = await client.get(f"/api/v1/knowledge-graph/nodes/{first_node_id}/neighbors")
    assert res_nbr.status_code == 200
    assert "neighbors" in res_nbr.json()

    # Test GET impact
    res_impact = await client.get(f"/api/v1/knowledge-graph/impact?scan_id={scan.id}&node_id={first_node_id}")
    assert res_impact.status_code == 200
    assert "impact_level" in res_impact.json()
