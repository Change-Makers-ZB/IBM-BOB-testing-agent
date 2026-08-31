"""
REST API endpoints for Phase 7: Unified Code Knowledge Graph (UCKG).
"""

from __future__ import annotations

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.uckg.diff import KnowledgeGraphDiffEngine
from app.analysis.uckg.impact import KnowledgeGraphImpactAnalyzer
from app.analysis.uckg.query_service import KnowledgeGraphQueryService
from app.config.database import get_db
from app.repositories.knowledge_graph_repository import KnowledgeGraphRepository
from app.repositories.scan_repository import ScanRepository

router = APIRouter()
scans_router = APIRouter()


@scans_router.get(
    "/scans/{scan_id}/knowledge-graph/summary",
    summary="Get Knowledge Graph Summary & Snapshot Metrics",
)
async def get_knowledge_graph_summary(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetch Knowledge Graph snapshot and metrics for a scan."""
    repo = KnowledgeGraphRepository(db)
    snapshot = await repo.get_snapshot(scan_id)
    metrics = await repo.get_metrics(scan_id)

    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Knowledge Graph snapshot not found for scan {scan_id}",
        )

    return {
        "scan_id": scan_id,
        "snapshot": snapshot,
        "metrics": metrics.metrics_data if metrics else None,
    }


@scans_router.get(
    "/scans/{scan_id}/knowledge-graph/nodes",
    summary="List Knowledge Graph Nodes",
)
async def list_knowledge_graph_nodes(
    scan_id: str,
    node_type: Optional[str] = Query(None, description="Filter by node_type"),
    language: Optional[str] = Query(None, description="Filter by language"),
    file_id: Optional[str] = Query(None, description="Filter by file_id"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List canonical nodes for a scan with optional filters."""
    repo = KnowledgeGraphRepository(db)
    items, total = await repo.list_nodes(
        scan_id=scan_id,
        node_type=node_type,
        language=language,
        file_id=file_id,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@scans_router.get(
    "/scans/{scan_id}/knowledge-graph/edges",
    summary="List Knowledge Graph Edges",
)
async def list_knowledge_graph_edges(
    scan_id: str,
    edge_type: Optional[str] = Query(None, description="Filter by edge_type"),
    phase_origin: Optional[str] = Query(None, description="Filter by phase_origin"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List canonical edges for a scan with optional filters."""
    repo = KnowledgeGraphRepository(db)
    items, total = await repo.list_edges(
        scan_id=scan_id,
        edge_type=edge_type,
        phase_origin=phase_origin,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@scans_router.get(
    "/scans/{scan_id}/knowledge-graph/integrity",
    summary="Get Knowledge Graph Integrity Metrics",
)
async def get_knowledge_graph_integrity(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetch Graph Integrity metrics for a scan."""
    repo = KnowledgeGraphRepository(db)
    snapshot = await repo.get_snapshot(scan_id)
    metrics = await repo.get_metrics(scan_id)

    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Knowledge Graph not found for scan {scan_id}",
        )

    return {
        "scan_id": scan_id,
        "node_count": snapshot.node_count,
        "edge_count": snapshot.edge_count,
        "provenance_completeness": snapshot.provenance_completeness,
        "resolution_rate": snapshot.resolution_rate,
        "orphan_count": snapshot.orphan_count,
        "duplicate_count": snapshot.duplicate_count,
        "metrics": metrics.metrics_data if metrics else {},
    }


@router.get(
    "/knowledge-graph/nodes/{node_id}",
    summary="Get Single Node Details",
)
async def get_knowledge_graph_node(
    node_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetch details for a single node."""
    repo = KnowledgeGraphRepository(db)
    node = await repo.get_node_by_id(node_id)
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node {node_id} not found",
        )
    return node


@router.get(
    "/knowledge-graph/nodes/{node_id}/neighbors",
    summary="Get Node Neighborhood",
)
async def get_node_neighbors(
    node_id: str,
    max_depth: int = Query(1, ge=1, le=5),
    edge_types: Optional[List[str]] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Get incoming and outgoing neighbor nodes and edges."""
    service = KnowledgeGraphQueryService(db)
    return await service.get_neighbors(node_id, max_depth=max_depth, edge_types=edge_types, limit=limit)


@router.get(
    "/knowledge-graph/nodes/{node_id}/callers",
    summary="Get Callers of a Function/Method Node",
)
async def get_node_callers(
    node_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get incoming caller functions targeting this node."""
    service = KnowledgeGraphQueryService(db)
    return await service.get_callers(node_id)


@router.get(
    "/knowledge-graph/nodes/{node_id}/callees",
    summary="Get Callees Invoked by a Node",
)
async def get_node_callees(
    node_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get outgoing target functions invoked by this node."""
    service = KnowledgeGraphQueryService(db)
    return await service.get_callees(node_id)


@router.get(
    "/knowledge-graph/nodes/{node_id}/dependencies",
    summary="Get Node Dependencies",
)
async def get_node_dependencies(
    node_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get target dependencies of this node."""
    service = KnowledgeGraphQueryService(db)
    return await service.get_dependencies(node_id)


@router.get(
    "/knowledge-graph/nodes/{node_id}/dependents",
    summary="Get Dependent Nodes",
)
async def get_node_dependents(
    node_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get nodes depending on this node."""
    service = KnowledgeGraphQueryService(db)
    return await service.get_dependents(node_id)


@router.get(
    "/knowledge-graph/nodes/{node_id}/provenance",
    summary="Get Node Provenance",
)
async def get_node_provenance(
    node_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get full provenance information for a node."""
    repo = KnowledgeGraphRepository(db)
    node = await repo.get_node_by_id(node_id)
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")

    return {
        "node_id": node.id,
        "phase_origin": node.phase_origin,
        "semantic_status": node.semantic_status,
        "canonical_key": node.canonical_key,
        "file_id": node.file_id,
        "source_coordinates": {
            "start_line": node.start_line,
            "start_column": node.start_column,
            "end_line": node.end_line,
            "end_column": node.end_column,
        },
        "metadata": node.node_metadata,
    }


@router.get(
    "/knowledge-graph/path",
    summary="Find Relationship Path Between Two Nodes",
)
async def find_knowledge_graph_path(
    source: str = Query(..., description="Source node ID"),
    target: str = Query(..., description="Target node ID"),
    max_depth: int = Query(5, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
):
    """Find a relationship path between source and target nodes."""
    service = KnowledgeGraphQueryService(db)
    res = await service.find_path(source, target, max_depth=max_depth)
    if not res:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No graph path found between {source} and {target}",
        )
    return res.to_dict()


@router.get(
    "/knowledge-graph/impact",
    summary="Perform Change Impact Analysis",
)
async def get_knowledge_graph_impact(
    scan_id: str = Query(..., description="Scan ID"),
    node_id: str = Query(..., description="Target Node ID"),
    max_depth: int = Query(5, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
):
    """Calculate direct and transitive change impact for a modified node."""
    analyzer = KnowledgeGraphImpactAnalyzer(db)
    res = await analyzer.analyze(scan_id=scan_id, node_id=node_id, max_depth=max_depth)
    return res.to_dict()


@router.get(
    "/knowledge-graph/diff",
    summary="Compare Knowledge Graph Diffs Between Scans",
)
async def compare_knowledge_graph_diff(
    scan_id_a: str = Query(..., description="Scan ID A (Baseline)"),
    scan_id_b: str = Query(..., description="Scan ID B (Target)"),
    db: AsyncSession = Depends(get_db),
):
    """Compare graph snapshots between Scan A and Scan B."""
    engine = KnowledgeGraphDiffEngine(db)
    res = await engine.compare(scan_id_a=scan_id_a, scan_id_b=scan_id_b)
    return res.to_dict()
