"""
Unit tests for RequirementEngine.
"""

import pytest

from app.analysis.qa.requirement_engine import RequirementEngine
from app.models.file_record import FileRecord


@pytest.mark.asyncio
async def test_requirement_extraction(db_session):
    scan_id = "test_scan_123"
    fr = FileRecord(
        id="fr_1",
        scan_id=scan_id,
        absolute_path="/app/api/openapi.json",
        relative_path="api/openapi.json",
        filename="openapi.json",
        line_count=50,
    )
    db_session.add(fr)
    await db_session.flush()

    engine = RequirementEngine(db_session)
    reqs, traces = await engine.extract_and_map_requirements(scan_id)

    assert len(reqs) > 0
    assert reqs[0].scan_id == scan_id
    assert reqs[0].title is not None
    assert reqs[0].requirement_type is not None
