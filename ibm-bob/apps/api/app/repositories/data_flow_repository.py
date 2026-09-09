"""Async SQLAlchemy Repository for Phase 6 Data Flow entities and facts."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.data_flow import (
    ClosureCaptureModel,
    DataDefinitionModel,
    DataFlowEdgeModel,
    DataFlowFactModel,
    DataFlowMetricModel,
    DataFlowSummaryModel,
    DataUseModel,
    DefUseEdgeModel,
    VariableLifetimeModel,
)


class DataFlowRepository:
    """Async repository for persisting and retrieving Data Flow analysis data."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Persistence ──────────────────────────────────────────────────────────

    async def bulk_create_definitions(self, models: list[DataDefinitionModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_uses(self, models: list[DataUseModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_def_use_edges(self, models: list[DefUseEdgeModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_data_flow_edges(self, models: list[DataFlowEdgeModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_facts(self, models: list[DataFlowFactModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_summaries(self, models: list[DataFlowSummaryModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_lifetimes(self, models: list[VariableLifetimeModel]) -> None:
        self._session.add_all(models)

    async def bulk_create_closure_captures(self, models: list[ClosureCaptureModel]) -> None:
        self._session.add_all(models)

    async def save_metrics(self, model: DataFlowMetricModel) -> None:
        self._session.add(model)

    # ── Queries ──────────────────────────────────────────────────────────────

    async def get_data_flow_metrics(self, scan_id: uuid.UUID | str) -> DataFlowMetricModel | None:
        stmt = sa.select(DataFlowMetricModel).where(DataFlowMetricModel.scan_id == str(scan_id))
        res = await self._session.execute(stmt)
        return res.scalar_one_or_none()

    async def list_definitions(
        self, scan_id: uuid.UUID | str, symbol_id: str | None = None, limit: int = 50, offset: int = 0
    ) -> tuple[Sequence[DataDefinitionModel], int]:
        stmt = sa.select(DataDefinitionModel).where(DataDefinitionModel.scan_id == str(scan_id))
        if symbol_id:
            stmt = stmt.where(DataDefinitionModel.symbol_id == symbol_id)

        count_stmt = sa.select(sa.func.count()).select_from(stmt.subquery())
        total = (await self._session.execute(count_stmt)).scalar() or 0

        stmt = stmt.order_by(DataDefinitionModel.source_line).limit(limit).offset(offset)
        res = await self._session.execute(stmt)
        return res.scalars().all(), total

    async def list_uses(
        self, scan_id: uuid.UUID | str, symbol_id: str | None = None, limit: int = 50, offset: int = 0
    ) -> tuple[Sequence[DataUseModel], int]:
        stmt = sa.select(DataUseModel).where(DataUseModel.scan_id == str(scan_id))
        if symbol_id:
            stmt = stmt.where(DataUseModel.symbol_id == symbol_id)

        count_stmt = sa.select(sa.func.count()).select_from(stmt.subquery())
        total = (await self._session.execute(count_stmt)).scalar() or 0

        stmt = stmt.order_by(DataUseModel.source_line).limit(limit).offset(offset)
        res = await self._session.execute(stmt)
        return res.scalars().all(), total

    async def list_edges(
        self, scan_id: uuid.UUID | str, symbol_id: str | None = None, limit: int = 50, offset: int = 0
    ) -> tuple[Sequence[DataFlowEdgeModel], int]:
        stmt = sa.select(DataFlowEdgeModel).where(DataFlowEdgeModel.scan_id == str(scan_id))
        if symbol_id:
            stmt = stmt.where(
                sa.or_(
                    DataFlowEdgeModel.source_symbol_id == symbol_id,
                    DataFlowEdgeModel.target_symbol_id == symbol_id,
                )
            )

        count_stmt = sa.select(sa.func.count()).select_from(stmt.subquery())
        total = (await self._session.execute(count_stmt)).scalar() or 0

        stmt = stmt.limit(limit).offset(offset)
        res = await self._session.execute(stmt)
        return res.scalars().all(), total

    async def get_variable_lifetime(
        self, scan_id: uuid.UUID | str, symbol_id: str
    ) -> VariableLifetimeModel | None:
        stmt = sa.select(VariableLifetimeModel).where(
            VariableLifetimeModel.scan_id == str(scan_id),
            VariableLifetimeModel.symbol_id == symbol_id,
        )
        res = await self._session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_function_summary(
        self, scan_id: uuid.UUID | str, symbol_id: str
    ) -> DataFlowSummaryModel | None:
        stmt = sa.select(DataFlowSummaryModel).where(
            DataFlowSummaryModel.scan_id == str(scan_id),
            DataFlowSummaryModel.symbol_id == symbol_id,
        )
        res = await self._session.execute(stmt)
        return res.scalar_one_or_none()

    async def list_uninitialized_uses(
        self, scan_id: uuid.UUID | str, limit: int = 50, offset: int = 0
    ) -> tuple[Sequence[DataUseModel], int]:
        stmt = sa.select(DataUseModel).where(
            DataUseModel.scan_id == str(scan_id),
            DataUseModel.metadata_json["is_uninitialized"].as_boolean() == True,
        )
        count_stmt = sa.select(sa.func.count()).select_from(stmt.subquery())
        total = (await self._session.execute(count_stmt)).scalar() or 0
        stmt = stmt.limit(limit).offset(offset)
        res = await self._session.execute(stmt)
        return res.scalars().all(), total

    async def list_dead_definitions(
        self, scan_id: uuid.UUID | str, limit: int = 50, offset: int = 0
    ) -> tuple[Sequence[DataDefinitionModel], int]:
        stmt = sa.select(DataDefinitionModel).where(
            DataDefinitionModel.scan_id == str(scan_id),
            DataDefinitionModel.metadata_json["is_dead_definition"].as_boolean() == True,
        )
        count_stmt = sa.select(sa.func.count()).select_from(stmt.subquery())
        total = (await self._session.execute(count_stmt)).scalar() or 0
        stmt = stmt.limit(limit).offset(offset)
        res = await self._session.execute(stmt)
        return res.scalars().all(), total

    async def list_dead_stores(
        self, scan_id: uuid.UUID | str, limit: int = 50, offset: int = 0
    ) -> tuple[Sequence[DataDefinitionModel], int]:
        stmt = sa.select(DataDefinitionModel).where(
            DataDefinitionModel.scan_id == str(scan_id),
            DataDefinitionModel.metadata_json["is_dead_store"].as_boolean() == True,
        )
        count_stmt = sa.select(sa.func.count()).select_from(stmt.subquery())
        total = (await self._session.execute(count_stmt)).scalar() or 0
        stmt = stmt.limit(limit).offset(offset)
        res = await self._session.execute(stmt)
        return res.scalars().all(), total

    async def get_symbol_data_flow(
        self, scan_id: uuid.UUID | str, symbol_id: str
    ) -> dict[str, Any]:
        defs_stmt = sa.select(DataDefinitionModel).where(
            DataDefinitionModel.scan_id == str(scan_id),
            DataDefinitionModel.symbol_id == symbol_id,
        )
        uses_stmt = sa.select(DataUseModel).where(
            DataUseModel.scan_id == str(scan_id),
            DataUseModel.symbol_id == symbol_id,
        )
        edges_stmt = sa.select(DataFlowEdgeModel).where(
            DataFlowEdgeModel.scan_id == str(scan_id),
            sa.or_(
                DataFlowEdgeModel.source_symbol_id == symbol_id,
                DataFlowEdgeModel.target_symbol_id == symbol_id,
            ),
        )
        defs = (await self._session.execute(defs_stmt)).scalars().all()
        uses = (await self._session.execute(uses_stmt)).scalars().all()
        edges = (await self._session.execute(edges_stmt)).scalars().all()
        return {"definitions": defs, "uses": uses, "edges": edges}

    async def get_cfg_data_flow(
        self, scan_id: uuid.UUID | str, cfg_id: str
    ) -> dict[str, Any]:
        defs_stmt = sa.select(DataDefinitionModel).where(
            DataDefinitionModel.scan_id == str(scan_id),
            DataDefinitionModel.cfg_id == cfg_id,
        )
        uses_stmt = sa.select(DataUseModel).where(
            DataUseModel.scan_id == str(scan_id),
            DataUseModel.cfg_id == cfg_id,
        )
        edges_stmt = sa.select(DataFlowEdgeModel).where(
            DataFlowEdgeModel.scan_id == str(scan_id),
        )
        defs = (await self._session.execute(defs_stmt)).scalars().all()
        uses = (await self._session.execute(uses_stmt)).scalars().all()
        edges = (await self._session.execute(edges_stmt)).scalars().all()
        cfg_def_ids = {d.id for d in defs}
        cfg_use_ids = {u.id for u in uses}
        cfg_edges = [
            e for e in edges
            if e.source_entity_id in cfg_def_ids or e.target_entity_id in cfg_def_ids or
               e.source_entity_id in cfg_use_ids or e.target_entity_id in cfg_use_ids
        ]
        return {"definitions": defs, "uses": uses, "edges": cfg_edges}
