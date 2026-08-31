"""
Async Database Repository for Phase 16: Release Intelligence, Deployment Risk Analysis & Go/No-Go Decision Engine.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.release_engine import (
    DatabaseMigrationAssessment,
    DeploymentAuthorization,
    DeploymentHistory,
    PostDeploymentValidation,
    Release,
    ReleaseApproval,
    ReleaseArtifact,
    ReleaseAuditEvent,
    ReleaseChangeset,
    ReleaseChecklist,
    ReleaseComparison,
    ReleaseDecision,
    ReleaseEvidence,
    ReleaseException,
    ReleaseReadiness,
    ReleaseRisk,
    RollbackAssessment,
)


class ReleaseRepository:
    """Async repository handling Phase 16 Release Intelligence persistence and queries."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_release(self, release: Release) -> Release:
        self.session.add(release)
        await self.session.flush()
        return release

    async def get_release(self, release_id: str) -> Release | None:
        res = await self.session.scalars(select(Release).where(Release.id == release_id))
        return res.first()

    async def list_releases(self, project_id: str | None = None, limit: int = 50) -> list[Release]:
        stmt = select(Release)
        if project_id:
            stmt = stmt.where(Release.project_id == project_id)
        stmt = stmt.order_by(Release.created_at.desc()).limit(limit)
        res = await self.session.scalars(stmt)
        return list(res.all())

    async def save_release_analysis(
        self,
        *,
        release: Release,
        changeset: ReleaseChangeset,
        risk: ReleaseRisk,
        readiness: ReleaseReadiness,
        checklists: list[ReleaseChecklist],
        evidences: list[ReleaseEvidence],
        decision: ReleaseDecision,
        migration: DatabaseMigrationAssessment | None = None,
        rollback: RollbackAssessment | None = None,
        artifact: ReleaseArtifact | None = None,
    ) -> None:
        self.session.add(release)
        self.session.add(changeset)
        self.session.add(risk)
        self.session.add(readiness)
        self.session.add(decision)

        if migration:
            self.session.add(migration)
        if rollback:
            self.session.add(rollback)
        if artifact:
            self.session.add(artifact)

        for c in checklists:
            self.session.add(c)
        for ev in evidences:
            self.session.add(ev)

        await self.session.flush()

    async def get_changeset(self, release_id: str) -> ReleaseChangeset | None:
        res = await self.session.scalars(select(ReleaseChangeset).where(ReleaseChangeset.release_id == release_id))
        return res.first()

    async def get_risk(self, release_id: str) -> ReleaseRisk | None:
        res = await self.session.scalars(select(ReleaseRisk).where(ReleaseRisk.release_id == release_id))
        return res.first()

    async def get_readiness(self, release_id: str) -> ReleaseReadiness | None:
        res = await self.session.scalars(select(ReleaseReadiness).where(ReleaseReadiness.release_id == release_id))
        return res.first()

    async def get_decision(self, release_id: str) -> ReleaseDecision | None:
        res = await self.session.scalars(select(ReleaseDecision).where(ReleaseDecision.release_id == release_id))
        return res.first()

    async def get_checklists(self, release_id: str) -> list[ReleaseChecklist]:
        res = await self.session.scalars(select(ReleaseChecklist).where(ReleaseChecklist.release_id == release_id))
        return list(res.all())

    async def get_evidences(self, release_id: str) -> list[ReleaseEvidence]:
        res = await self.session.scalars(select(ReleaseEvidence).where(ReleaseEvidence.release_id == release_id))
        return list(res.all())

    async def get_migration(self, release_id: str) -> DatabaseMigrationAssessment | None:
        res = await self.session.scalars(select(DatabaseMigrationAssessment).where(DatabaseMigrationAssessment.release_id == release_id))
        return res.first()

    async def get_rollback(self, release_id: str) -> RollbackAssessment | None:
        res = await self.session.scalars(select(RollbackAssessment).where(RollbackAssessment.release_id == release_id))
        return res.first()

    async def get_artifact(self, release_id: str) -> ReleaseArtifact | None:
        res = await self.session.scalars(select(ReleaseArtifact).where(ReleaseArtifact.release_id == release_id))
        return res.first()

    async def add_approval(self, approval: ReleaseApproval) -> None:
        self.session.add(approval)
        await self.session.flush()

    async def get_approvals(self, release_id: str) -> list[ReleaseApproval]:
        res = await self.session.scalars(select(ReleaseApproval).where(ReleaseApproval.release_id == release_id))
        return list(res.all())

    async def add_exception(self, exc: ReleaseException) -> None:
        self.session.add(exc)
        await self.session.flush()

    async def get_exceptions(self, release_id: str) -> list[ReleaseException]:
        res = await self.session.scalars(select(ReleaseException).where(ReleaseException.release_id == release_id))
        return list(res.all())

    async def save_authorization(self, auth: DeploymentAuthorization) -> None:
        self.session.add(auth)
        await self.session.flush()

    async def get_authorizations(self, release_id: str) -> list[DeploymentAuthorization]:
        res = await self.session.scalars(select(DeploymentAuthorization).where(DeploymentAuthorization.release_id == release_id))
        return list(res.all())

    async def save_deployment(self, dep: DeploymentHistory) -> None:
        self.session.add(dep)
        await self.session.flush()

    async def save_post_validation(self, val: PostDeploymentValidation) -> None:
        self.session.add(val)
        await self.session.flush()

    async def save_audit(self, audit: ReleaseAuditEvent) -> None:
        self.session.add(audit)
        await self.session.flush()
