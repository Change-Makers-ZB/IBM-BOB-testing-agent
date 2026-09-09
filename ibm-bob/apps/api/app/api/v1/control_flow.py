"""REST API endpoints for Phase 5 Control Flow Intelligence Engine."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.controlflow.cfg_model import BasicBlock as InMemBlock
from app.analysis.controlflow.cfg_model import ControlFlowEdge as InMemEdge
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.controlflow.dominators import DominatorAnalyzer
from app.analysis.controlflow.path_analyzer import PathAnalyzer
from app.config.database import get_db
from app.repositories.cfg_repository import CFGRepository
from app.schemas.cfg import (
    CFGBlockResponse,
    CFGBranchResponse,
    CFGEdgeResponse,
    CFGListResponse,
    CFGLoopResponse,
    CFGResponse,
    CFGSummaryResponse,
    DominatorsResponse,
    PathAnalysisResponse,
)

router = APIRouter()
scans_router = APIRouter()
symbols_router = APIRouter()


@scans_router.get(
    "/scans/{scan_id}/cfg/summary",
    response_model=CFGSummaryResponse,
    summary="Get Control Flow Graph summary for a scan",
)
async def get_cfg_summary(
    scan_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> CFGSummaryResponse:
    repo = CFGRepository(db)
    summary = await repo.get_cfg_summary(scan_id)
    return CFGSummaryResponse(**summary)


@scans_router.get(
    "/scans/{scan_id}/cfgs",
    response_model=CFGListResponse,
    summary="List Control Flow Graphs for a scan",
)
async def list_cfgs_by_scan(
    scan_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> CFGListResponse:
    repo = CFGRepository(db)
    cfgs, total = await repo.list_cfgs_by_scan(scan_id, limit=limit, offset=offset)
    return CFGListResponse(
        items=[CFGResponse.model_validate(c) for c in cfgs],
        total=total,
    )


@symbols_router.get(
    "/symbols/{symbol_id}/cfg",
    response_model=CFGResponse,
    summary="Get Control Flow Graph for a specific symbol",
)
async def get_cfg_by_symbol(
    symbol_id: str,
    db: AsyncSession = Depends(get_db),
) -> CFGResponse:
    repo = CFGRepository(db)
    cfg = await repo.get_cfg_by_symbol(symbol_id)
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CFG for symbol '{symbol_id}' not found",
        )
    return CFGResponse.model_validate(cfg)


@router.get(
    "/cfgs/{cfg_id}",
    response_model=CFGResponse,
    summary="Get a Control Flow Graph by ID",
)
async def get_cfg(
    cfg_id: str,
    db: AsyncSession = Depends(get_db),
) -> CFGResponse:
    repo = CFGRepository(db)
    cfg = await repo.get_cfg_by_id(cfg_id)
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CFG '{cfg_id}' not found",
        )
    return CFGResponse.model_validate(cfg)


@router.get(
    "/cfgs/{cfg_id}/blocks",
    response_model=list[CFGBlockResponse],
    summary="Get Basic Blocks for a CFG",
)
async def get_cfg_blocks(
    cfg_id: str,
    db: AsyncSession = Depends(get_db),
) -> list[CFGBlockResponse]:
    repo = CFGRepository(db)
    blocks = await repo.get_cfg_blocks(cfg_id)
    return [CFGBlockResponse.model_validate(b) for b in blocks]


@router.get(
    "/cfgs/{cfg_id}/edges",
    response_model=list[CFGEdgeResponse],
    summary="Get Control Flow Edges for a CFG",
)
async def get_cfg_edges(
    cfg_id: str,
    db: AsyncSession = Depends(get_db),
) -> list[CFGEdgeResponse]:
    repo = CFGRepository(db)
    edges = await repo.get_cfg_edges(cfg_id)
    return [CFGEdgeResponse.model_validate(e) for e in edges]


@router.get(
    "/cfgs/{cfg_id}/branches",
    response_model=list[CFGBranchResponse],
    summary="Get Branches for a CFG",
)
async def get_cfg_branches(
    cfg_id: str,
    db: AsyncSession = Depends(get_db),
) -> list[CFGBranchResponse]:
    repo = CFGRepository(db)
    branches = await repo.get_cfg_branches(cfg_id)
    return [CFGBranchResponse.model_validate(b) for b in branches]


@router.get(
    "/cfgs/{cfg_id}/loops",
    response_model=list[CFGLoopResponse],
    summary="Get Loops for a CFG",
)
async def get_cfg_loops(
    cfg_id: str,
    db: AsyncSession = Depends(get_db),
) -> list[CFGLoopResponse]:
    repo = CFGRepository(db)
    loops = await repo.get_cfg_loops(cfg_id)
    return [CFGLoopResponse.model_validate(l) for l in loops]


@router.get(
    "/cfgs/{cfg_id}/dominators",
    response_model=DominatorsResponse,
    summary="Get Dominator and Post-Dominator trees for a CFG",
)
async def get_cfg_dominators(
    cfg_id: str,
    db: AsyncSession = Depends(get_db),
) -> DominatorsResponse:
    repo = CFGRepository(db)
    cfg = await repo.get_cfg_by_id(cfg_id)
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CFG '{cfg_id}' not found",
        )

    db_blocks = await repo.get_cfg_blocks(cfg_id)
    db_edges = await repo.get_cfg_edges(cfg_id)

    # Reconstruct in-memory CFG structure for analysis
    in_mem_cfg = InMemCFG(
        cfg_id=cfg.id,
        scan_id=cfg.scan_id,
        file_id=cfg.file_id,
        symbol_id=cfg.symbol_id,
        name=cfg.name,
        entry_block_id=cfg.entry_block_id or "",
        exit_block_id=cfg.exit_block_id or "",
    )
    for b in db_blocks:
        in_mem_cfg.blocks[b.id] = InMemBlock(
            block_id=b.id, cfg_id=b.cfg_id, sequence_number=b.sequence_number, block_type=b.block_type
        )
    for e in db_edges:
        in_mem_cfg.edges.append(
            InMemEdge(
                edge_id=e.id,
                cfg_id=e.cfg_id,
                source_block_id=e.source_block_id,
                target_block_id=e.target_block_id,
                edge_type=e.edge_type,
            )
        )

    dom_analyzer = DominatorAnalyzer()
    dom = dom_analyzer.compute_dominators(in_mem_cfg)
    idom = dom_analyzer.compute_immediate_dominators(dom, in_mem_cfg.entry_block_id)
    pdom = dom_analyzer.compute_post_dominators(in_mem_cfg)
    ipdom = dom_analyzer.compute_immediate_post_dominators(pdom, in_mem_cfg.exit_block_id)

    return DominatorsResponse(
        cfg_id=cfg_id,
        dominators={k: list(v) for k, v in dom.items()},
        immediate_dominators=idom,
        post_dominators={k: list(v) for k, v in pdom.items()},
        immediate_post_dominators=ipdom,
    )


@router.get(
    "/cfgs/{cfg_id}/paths",
    response_model=PathAnalysisResponse,
    summary="Find bounded execution paths between basic blocks",
)
async def find_paths(
    cfg_id: str,
    start_block_id: str = Query(...),
    target_block_id: str = Query(...),
    max_depth: int = Query(50, ge=1, le=100),
    max_paths: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> PathAnalysisResponse:
    repo = CFGRepository(db)
    cfg = await repo.get_cfg_by_id(cfg_id)
    if not cfg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CFG '{cfg_id}' not found",
        )

    db_blocks = await repo.get_cfg_blocks(cfg_id)
    db_edges = await repo.get_cfg_edges(cfg_id)

    in_mem_cfg = InMemCFG(
        cfg_id=cfg.id,
        scan_id=cfg.scan_id,
        file_id=cfg.file_id,
        symbol_id=cfg.symbol_id,
        name=cfg.name,
        entry_block_id=cfg.entry_block_id or "",
        exit_block_id=cfg.exit_block_id or "",
    )
    for b in db_blocks:
        in_mem_cfg.blocks[b.id] = InMemBlock(
            block_id=b.id, cfg_id=b.cfg_id, sequence_number=b.sequence_number, block_type=b.block_type
        )
    for e in db_edges:
        in_mem_cfg.edges.append(
            InMemEdge(
                edge_id=e.id,
                cfg_id=e.cfg_id,
                source_block_id=e.source_block_id,
                target_block_id=e.target_block_id,
                edge_type=e.edge_type,
            )
        )

    path_analyzer = PathAnalyzer()
    paths = path_analyzer.find_all_paths(
        in_mem_cfg, start_block_id, target_block_id, max_depth=max_depth, max_paths=max_paths, timeout_seconds=1.5
    )

    return PathAnalysisResponse(
        cfg_id=cfg_id,
        start_block_id=start_block_id,
        target_block_id=target_block_id,
        total_paths_found=len(paths),
        paths=paths,
    )
