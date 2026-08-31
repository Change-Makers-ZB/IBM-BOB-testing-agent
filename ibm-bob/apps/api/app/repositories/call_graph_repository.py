"""CallGraphRepository — database access object for Phase 4 Call Graph models."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.call_edge import CallEdge
from app.models.call_site import CallSite


class CallGraphRepository:
    """Async repository for CallSite and CallEdge entities."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save_call_sites(self, call_sites: list[CallSite]) -> None:
        """Batch insert call sites into database in chunks."""
        if not call_sites:
            return
        chunk_size = 100
        for i in range(0, len(call_sites), chunk_size):
            self._session.add_all(call_sites[i : i + chunk_size])
            await self._session.flush()

    async def save_call_edges(self, call_edges: list[CallEdge]) -> None:
        """Batch insert call edges into database in chunks."""
        if not call_edges:
            return
        chunk_size = 100
        for i in range(0, len(call_edges), chunk_size):
            self._session.add_all(call_edges[i : i + chunk_size])
            await self._session.flush()

    async def list_call_sites(
        self, scan_id: uuid.UUID | str, limit: int = 50, offset: int = 0
    ) -> tuple[list[CallSite], int]:
        sid = str(scan_id)
        count_stmt = select(func.count()).select_from(CallSite).where(CallSite.scan_id == sid)
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(CallSite)
            .where(CallSite.scan_id == sid)
            .order_by(CallSite.start_line.asc())
            .limit(limit)
            .offset(offset)
        )
        res = await self._session.execute(stmt)
        return list(res.scalars().all()), total

    async def list_call_edges(
        self, scan_id: uuid.UUID | str, limit: int = 50, offset: int = 0
    ) -> tuple[list[CallEdge], int]:
        sid = str(scan_id)
        count_stmt = select(func.count()).select_from(CallEdge).where(CallEdge.scan_id == sid)
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(CallEdge)
            .where(CallEdge.scan_id == sid)
            .order_by(CallEdge.source_line.asc())
            .limit(limit)
            .offset(offset)
        )
        res = await self._session.execute(stmt)
        return list(res.scalars().all()), total

    async def get_callers_for_symbol(self, symbol_id: str) -> list[CallEdge]:
        stmt = select(CallEdge).where(CallEdge.callee_symbol_id == symbol_id)
        res = await self._session.execute(stmt)
        return list(res.scalars().all())

    async def get_callees_for_symbol(self, symbol_id: str) -> list[CallEdge]:
        stmt = select(CallEdge).where(CallEdge.caller_symbol_id == symbol_id)
        res = await self._session.execute(stmt)
        return list(res.scalars().all())

    async def get_summary(self, scan_id: uuid.UUID | str) -> dict[str, Any]:
        sid = str(scan_id)
        sites, total_sites = await self.list_call_sites(sid, limit=1000)
        edges, total_edges = await self.list_call_edges(sid, limit=1000)

        resolved = sum(1 for s in sites if s.resolution_status == "resolved")
        unresolved = sum(1 for s in sites if s.resolution_status == "unresolved")
        ambiguous = sum(1 for s in sites if s.resolution_status == "ambiguous")
        dynamic = sum(1 for s in sites if s.resolution_status == "dynamic")
        external = sum(1 for s in sites if s.resolution_status == "external")

        rate = (resolved / total_sites * 100.0) if total_sites > 0 else 0.0

        return {
            "scan_id": sid,
            "total_call_sites": total_sites,
            "total_call_edges": total_edges,
            "resolved_calls": resolved,
            "unresolved_calls": unresolved,
            "ambiguous_calls": ambiguous,
            "dynamic_calls": dynamic,
            "external_calls": external,
            "resolution_rate_percentage": round(rate, 2),
            "max_fan_in": 0,
            "max_fan_out": 0,
        }
