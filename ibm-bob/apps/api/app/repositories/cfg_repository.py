"""Async SQLAlchemy database repository for Phase 5 Control Flow Graphs."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.models.cfg import CFGBlock, CFGBranch, CFGEdge, CFGLoop, ControlFlowGraph


class CFGRepository:
    """Repository handling persistence and queries for Control Flow Graphs."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_cfgs(self, cfgs: list[InMemCFG]) -> None:
        """Batch save in-memory ControlFlowGraph instances with 100-chunk flushes."""
        if not cfgs:
            return

        # Prepare ORM objects
        db_cfgs: list[ControlFlowGraph] = []
        db_blocks: list[CFGBlock] = []
        db_edges: list[CFGEdge] = []
        db_branches: list[CFGBranch] = []
        db_loops: list[CFGLoop] = []

        for c in cfgs:
            db_cfgs.append(
                ControlFlowGraph(
                    id=c.cfg_id,
                    scan_id=c.scan_id,
                    file_id=c.file_id,
                    symbol_id=c.symbol_id,
                    name=c.name,
                    entry_block_id=c.entry_block_id,
                    exit_block_id=c.exit_block_id,
                    total_blocks=c.metrics.total_basic_blocks,
                    total_edges=c.metrics.total_edges,
                    total_branches=c.metrics.total_branches,
                    total_loops=c.metrics.total_loops,
                    cyclomatic_complexity=c.metrics.cyclomatic_complexity,
                    has_unreachable_blocks=(c.metrics.unreachable_blocks > 0),
                    metadata_json=c.metadata,
                )
            )

            for b in c.blocks.values():
                db_blocks.append(
                    CFGBlock(
                        id=b.block_id,
                        cfg_id=b.cfg_id,
                        scan_id=c.scan_id,
                        sequence_number=b.sequence_number,
                        node_ids=b.node_ids,
                        statement_count=b.statement_count,
                        start_line=b.start_line,
                        start_column=b.start_column,
                        end_line=b.end_line,
                        end_column=b.end_column,
                        block_type=b.block_type,
                        is_entry=b.is_entry,
                        is_exit=b.is_exit,
                        metadata_json=b.metadata,
                    )
                )

            for e in c.edges:
                db_edges.append(
                    CFGEdge(
                        id=e.edge_id,
                        cfg_id=e.cfg_id,
                        scan_id=c.scan_id,
                        source_block_id=e.source_block_id,
                        target_block_id=e.target_block_id,
                        edge_type=e.edge_type,
                        condition=e.condition,
                        condition_node_id=e.condition_node_id,
                        label=e.label,
                        source_line=e.source_location,
                        target_line=e.target_location,
                        metadata_json=e.metadata,
                    )
                )

            for br in c.branches:
                db_branches.append(
                    CFGBranch(
                        id=br.branch_id,
                        cfg_id=br.cfg_id,
                        scan_id=c.scan_id,
                        condition_node_id=br.condition_node_id,
                        branch_type=br.branch_type,
                        true_target_block_id=br.true_target,
                        false_target_block_id=br.false_target,
                        source_line=br.source_location,
                        metadata_json=br.metadata,
                    )
                )

            for lp in c.loops:
                db_loops.append(
                    CFGLoop(
                        id=lp.loop_id,
                        cfg_id=lp.cfg_id,
                        scan_id=c.scan_id,
                        header_block_id=lp.header_block_id,
                        body_block_ids=lp.body_blocks,
                        exit_block_ids=lp.exit_blocks,
                        back_edge_ids=lp.back_edges,
                        nesting_level=lp.nesting_level,
                        metadata_json=lp.metadata,
                    )
                )

        # Batch insert in chunks of 100
        for items in [db_cfgs, db_blocks, db_edges, db_branches, db_loops]:
            for i in range(0, len(items), 100):
                chunk = items[i : i + 100]
                self.session.add_all(chunk)
                await self.session.flush()

    async def get_cfg_summary(self, scan_id: uuid.UUID) -> dict[str, Any]:
        """Aggregate CFG summary metrics for a scan."""
        sid = str(scan_id)

        stmt = select(
            func.count(ControlFlowGraph.id).label("total_cfgs"),
            func.coalesce(func.sum(ControlFlowGraph.total_blocks), 0).label("total_blocks"),
            func.coalesce(func.sum(ControlFlowGraph.total_edges), 0).label("total_edges"),
            func.coalesce(func.sum(ControlFlowGraph.total_branches), 0).label("total_branches"),
            func.coalesce(func.sum(ControlFlowGraph.total_loops), 0).label("total_loops"),
            func.coalesce(func.avg(ControlFlowGraph.cyclomatic_complexity), 1.0).label("avg_complexity"),
            func.coalesce(func.max(ControlFlowGraph.cyclomatic_complexity), 1).label("max_complexity"),
        ).where(ControlFlowGraph.scan_id == sid)

        res = (await self.session.execute(stmt)).first()

        if not res:
            return {
                "scan_id": sid,
                "total_cfgs": 0,
                "total_basic_blocks": 0,
                "total_edges": 0,
                "total_branches": 0,
                "total_loops": 0,
                "average_cyclomatic_complexity": 1.0,
                "max_cyclomatic_complexity": 1,
            }

        return {
            "scan_id": sid,
            "total_cfgs": int(res.total_cfgs),
            "total_basic_blocks": int(res.total_blocks),
            "total_edges": int(res.total_edges),
            "total_branches": int(res.total_branches),
            "total_loops": int(res.total_loops),
            "average_cyclomatic_complexity": round(float(res.avg_complexity), 2),
            "max_cyclomatic_complexity": int(res.max_complexity),
        }

    async def list_cfgs_by_scan(
        self, scan_id: uuid.UUID, limit: int = 50, offset: int = 0
    ) -> tuple[list[ControlFlowGraph], int]:
        """List paginated CFGs for a scan."""
        sid = str(scan_id)
        stmt = (
            select(ControlFlowGraph)
            .where(ControlFlowGraph.scan_id == sid)
            .order_by(ControlFlowGraph.name)
            .offset(offset)
            .limit(limit)
        )
        count_stmt = select(func.count(ControlFlowGraph.id)).where(ControlFlowGraph.scan_id == sid)

        cfgs = list((await self.session.execute(stmt)).scalars().all())
        total = (await self.session.execute(count_stmt)).scalar() or 0

        return cfgs, total

    async def get_cfg_by_id(self, cfg_id: str) -> ControlFlowGraph | None:
        """Fetch a ControlFlowGraph by ID."""
        stmt = select(ControlFlowGraph).where(ControlFlowGraph.id == cfg_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_cfg_by_symbol(self, symbol_id: str) -> ControlFlowGraph | None:
        """Fetch a ControlFlowGraph by symbol ID."""
        stmt = select(ControlFlowGraph).where(ControlFlowGraph.symbol_id == symbol_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_cfg_blocks(self, cfg_id: str) -> list[CFGBlock]:
        """Fetch all BasicBlocks for a CFG."""
        stmt = select(CFGBlock).where(CFGBlock.cfg_id == cfg_id).order_by(CFGBlock.sequence_number)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_cfg_edges(self, cfg_id: str) -> list[CFGEdge]:
        """Fetch all ControlFlowEdges for a CFG."""
        stmt = select(CFGEdge).where(CFGEdge.cfg_id == cfg_id)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_cfg_branches(self, cfg_id: str) -> list[CFGBranch]:
        """Fetch all CFGBranches for a CFG."""
        stmt = select(CFGBranch).where(CFGBranch.cfg_id == cfg_id)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_cfg_loops(self, cfg_id: str) -> list[CFGLoop]:
        """Fetch all CFGLoops for a CFG."""
        stmt = select(CFGLoop).where(CFGLoop.cfg_id == cfg_id)
        return list((await self.session.execute(stmt)).scalars().all())
