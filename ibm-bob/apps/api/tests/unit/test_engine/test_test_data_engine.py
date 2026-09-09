"""
Unit tests for TestDataEngine.
"""

import pytest

from app.analysis.test_engine.test_data_engine import TestDataEngine


@pytest.mark.asyncio
async def test_test_data_engine(db_session):
    scan_id = "test_scan_123"
    engine = TestDataEngine(db_session)
    records = await engine.generate_test_data(
        scan_id=scan_id,
        target_name="process_payment",
        param_name="amount",
    )

    assert len(records) > 0
    categories = [r.category for r in records]
    assert "VALID" in categories
    assert "BOUNDARY" in categories
    assert "NULL" in categories
