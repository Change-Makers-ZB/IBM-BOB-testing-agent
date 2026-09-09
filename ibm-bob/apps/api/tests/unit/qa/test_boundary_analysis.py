"""
Unit tests for BoundaryAnalysisEngine.
"""

import pytest

from app.analysis.qa.boundary_analysis import BoundaryAnalysisEngine


@pytest.mark.asyncio
async def test_boundary_analysis(db_session):
    scan_id = "97041b42-c3da-4852-8860-dfef8ef22923"
    engine = BoundaryAnalysisEngine(db_session)
    boundaries = await engine.analyze_boundaries(scan_id)

    assert len(boundaries) > 0
    assert boundaries[0].scan_id == scan_id
    assert boundaries[0].symbol_name is not None
    assert boundaries[0].boundary_type in ["LOWER_BOUND", "UPPER_BOUND", "EQUAL_BOUNDARY"]
