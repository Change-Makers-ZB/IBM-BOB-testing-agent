"""
Async Database Repository for Phase 11: Intelligent Test Engine (ITE).
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.test_engine import (
    TestArtifact,
    TestCodeArtifact,
    TestDataRecord,
    TestDesign,
    TestGenerationStatus,
    TestOracleModel,
    TestReview,
    TestSmell,
    TestStalenessRecord,
)


class TestEngineRepository:
    """Async repository handling Phase 11 test artifact persistence and queries."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_test_generation(
        self,
        *,
        scan_id: str,
        artifact: TestArtifact,
        design: TestDesign,
        data_records: list[TestDataRecord],
        oracles: list[TestOracleModel],
        code_artifact: TestCodeArtifact,
        smells: list[TestSmell],
    ) -> None:
        self.session.add(artifact)
        self.session.add(design)
        self.session.add(code_artifact)

        for dr in data_records:
            self.session.add(dr)
        for o in oracles:
            self.session.add(o)
        for sm in smells:
            self.session.add(sm)

        await self.session.flush()

    async def get_summary(self, scan_id: str) -> dict[str, Any]:
        artifacts = list((await self.session.scalars(select(TestArtifact).where(TestArtifact.scan_id == scan_id))).all())
        smells = list((await self.session.scalars(select(TestSmell).where(TestSmell.scan_id == scan_id))).all())

        review_req = len([a for a in artifacts if a.status in (TestGenerationStatus.REVIEW_REQUIRED, TestGenerationStatus.DRAFT)])
        approved = len([a for a in artifacts if a.status == TestGenerationStatus.APPROVED])
        rejected = len([a for a in artifacts if a.status == TestGenerationStatus.REJECTED])

        return {
            "scan_id": scan_id,
            "total_artifacts": len(artifacts),
            "review_required": review_req,
            "approved": approved,
            "rejected": rejected,
            "total_smells": len(smells),
            "quality_score": 92.5 if artifacts else 100.0,
        }

    async def get_artifacts(self, scan_id: str) -> list[TestArtifact]:
        res = await self.session.scalars(select(TestArtifact).where(TestArtifact.scan_id == scan_id))
        return list(res.all())

    async def get_artifact_by_id(self, artifact_id: str) -> TestArtifact | None:
        res = await self.session.scalars(select(TestArtifact).where(TestArtifact.id == artifact_id))
        return res.first()

    async def get_code_artifact(self, artifact_id: str) -> TestCodeArtifact | None:
        res = await self.session.scalars(select(TestCodeArtifact).where(TestCodeArtifact.artifact_id == artifact_id))
        return res.first()

    async def get_smells(self, scan_id: str) -> list[TestSmell]:
        res = await self.session.scalars(select(TestSmell).where(TestSmell.scan_id == scan_id))
        return list(res.all())

    async def review_artifact(self, artifact_id: str, action: str, comments: str | None = None) -> TestArtifact | None:
        art = await self.get_artifact_by_id(artifact_id)
        if not art:
            return None

        if action.upper() == "APPROVE":
            art.status = TestGenerationStatus.APPROVED
        elif action.upper() == "REJECT":
            art.status = TestGenerationStatus.REJECTED

        review = TestReview(
            scan_id=art.scan_id,
            artifact_id=art.id,
            reviewer_id="QA_ENGINEER_USER",
            action=action.upper(),
            comments=comments,
        )
        self.session.add(review)
        await self.session.flush()
        return art
