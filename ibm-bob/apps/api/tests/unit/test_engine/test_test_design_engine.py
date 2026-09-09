"""
Unit tests for TestDesignEngine.
"""

import pytest

from app.analysis.test_engine.test_design_engine import TestDesignEngine


@pytest.mark.asyncio
async def test_test_design_engine(db_session):
    scan_id = "test_scan_123"
    engine = TestDesignEngine(db_session)
    design = await engine.design_test(
        scan_id=scan_id,
        target_name="process_payment",
        test_type="UNIT_TEST",
    )

    assert design.scan_id == scan_id
    assert design.target_name == "process_payment"
    assert design.objective is not None
    assert len(design.input_classes) > 0
    assert len(design.execution_path) > 0
