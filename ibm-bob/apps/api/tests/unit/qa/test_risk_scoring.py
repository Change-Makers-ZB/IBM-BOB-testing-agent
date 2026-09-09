"""
Unit tests for QARiskScoringEngine.
"""

import pytest

from app.analysis.qa.risk_scoring import QARiskScoringEngine
from app.models.file_record import FileRecord


@pytest.mark.asyncio
async def test_risk_scoring(db_session):
    scan_id = "test_scan_123"
    fr = FileRecord(
        id="fr_1",
        scan_id=scan_id,
        absolute_path="/app/main.py",
        relative_path="app/main.py",
        filename="main.py",
        line_count=100,
    )
    db_session.add(fr)
    await db_session.flush()

    engine = QARiskScoringEngine(db_session)
    scores = await engine.compute_risk_scores(scan_id, test_gaps=[])

    assert len(scores) > 0
    assert scores[0].scan_id == scan_id
    assert 0.0 <= scores[0].risk_score <= 100.0
    assert scores[0].explanation is not None
