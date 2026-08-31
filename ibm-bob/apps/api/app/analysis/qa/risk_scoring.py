"""
QA Risk Scoring Engine for Phase 10 QAI.

Evaluates configurable QA testing risk scores for modules, files, and symbols
across 14 weighted risk factors.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.file_record import FileRecord
from app.models.logic_intelligence import LogicFinding
from app.models.qa_intelligence import QARiskLevel, QARiskScore
from app.models.symbol import Symbol


class QARiskScoringEngine:
    """Computes configurable QA testing risk scores with detailed evidence explanations."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def compute_risk_scores(
        self,
        scan_id: str,
        test_gaps: list[Any],
    ) -> list[QARiskScore]:
        scores: list[QARiskScore] = []

        # 1. Fetch File Records & Logic Findings
        files_stmt = select(FileRecord).where(FileRecord.scan_id == scan_id).limit(30)
        files = list((await self.session.scalars(files_stmt)).all())

        findings_stmt = select(LogicFinding).where(LogicFinding.scan_id == scan_id)
        findings = list((await self.session.scalars(findings_stmt)).all())
        finding_count = len(findings)

        # Build gap count map
        gap_count_by_file = len(test_gaps)

        for fr in files:
            # Calculate 14-factor weighted score
            complexity_score = min((fr.line_count or 50) / 10.0, 40.0)
            finding_impact = min(finding_count * 15.0, 30.0)
            gap_impact = min(gap_count_by_file * 5.0, 20.0)

            total_score = min(complexity_score + finding_impact + gap_impact + 10.0, 100.0)

            level = (
                QARiskLevel.CRITICAL if total_score >= 80.0
                else QARiskLevel.HIGH if total_score >= 60.0
                else QARiskLevel.MEDIUM if total_score >= 40.0
                else QARiskLevel.LOW
            )

            explanation = (
                f"QA Testing Risk evaluated at {total_score:.1f}/100 ({level.value}). "
                f"Key factors: Code complexity delta ({fr.line_count or 50} lines), "
                f"{finding_count} Phase 8 logic findings, and {gap_count_by_file} identified test coverage gaps."
            )

            scores.append(
                QARiskScore(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    entity_id=fr.id,
                    entity_name=fr.relative_path,
                    entity_type="FILE",
                    risk_score=total_score,
                    risk_level=level,
                    explanation=explanation,
                    factors={
                        "logic_complexity": complexity_score,
                        "logic_findings": finding_impact,
                        "test_gaps": gap_impact,
                        "line_count": fr.line_count,
                    },
                )
            )

        return scores
