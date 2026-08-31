"""
Repository for Phase 8 Logic Intelligence Engine DB access.
"""

from __future__ import annotations

from typing import List, Optional, Tuple
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.logic_intelligence import (
    LogicAnalysisMetricsModel,
    LogicFinding,
    LogicalConditionModel,
    LogicRuleModel,
    PathFactModel,
    ProgramContractModel,
    ResourceContractModel,
    StateMachineModel,
    ValidationRuleModel,
)


class LogicRepository:
    """DB access layer for Phase 8 logic findings, rules, conditions, contracts, and metrics."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_summary_metrics(self, scan_id: str) -> Optional[LogicAnalysisMetricsModel]:
        stmt = select(LogicAnalysisMetricsModel).where(LogicAnalysisMetricsModel.scan_id == scan_id)
        return (await self.session.scalars(stmt)).first()

    async def get_findings(
        self,
        scan_id: str,
        severity: Optional[str] = None,
        confidence: Optional[float] = None,
        category: Optional[str] = None,
        finding_type: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[List[LogicFinding], int]:
        stmt = select(LogicFinding).where(LogicFinding.scan_id == scan_id)

        if severity:
            stmt = stmt.where(LogicFinding.severity == severity)
        if confidence is not None:
            stmt = stmt.where(LogicFinding.confidence >= confidence)
        if category:
            stmt = stmt.where(LogicFinding.category == category)
        if finding_type:
            stmt = stmt.where(LogicFinding.finding_type == finding_type)
        if status:
            stmt = stmt.where(LogicFinding.status == status)

        # Count total
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.scalar(count_stmt)) or 0

        # Paginate
        stmt = stmt.order_by(LogicFinding.created_at.desc()).limit(limit).offset(offset)
        items = (await self.session.scalars(stmt)).all()
        return list(items), total

    async def get_finding_by_id(self, finding_id: str) -> Optional[LogicFinding]:
        stmt = select(LogicFinding).where(LogicFinding.id == finding_id)
        return (await self.session.scalars(stmt)).first()

    async def get_symbol_findings(self, symbol_id: str) -> List[LogicFinding]:
        stmt = select(LogicFinding).where(LogicFinding.symbol_id == symbol_id)
        return list((await self.session.scalars(stmt)).all())

    async def get_rules(self) -> List[LogicRuleModel]:
        stmt = select(LogicRuleModel)
        return list((await self.session.scalars(stmt)).all())

    async def get_conditions(self, scan_id: str) -> List[LogicalConditionModel]:
        stmt = select(LogicalConditionModel).where(LogicalConditionModel.scan_id == scan_id)
        return list((await self.session.scalars(stmt)).all())

    async def get_contracts(self, scan_id: str) -> List[ProgramContractModel]:
        stmt = select(ProgramContractModel).where(ProgramContractModel.scan_id == scan_id)
        return list((await self.session.scalars(stmt)).all())

    async def get_state_machines(self, scan_id: str) -> List[StateMachineModel]:
        stmt = select(StateMachineModel).where(StateMachineModel.scan_id == scan_id)
        return list((await self.session.scalars(stmt)).all())

    async def get_resources(self, scan_id: str) -> List[ResourceContractModel]:
        stmt = select(ResourceContractModel).where(ResourceContractModel.scan_id == scan_id)
        return list((await self.session.scalars(stmt)).all())
