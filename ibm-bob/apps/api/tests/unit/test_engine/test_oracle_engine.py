"""
Unit tests for OracleEngine.
"""

import pytest

from app.analysis.test_engine.oracle_engine import OracleEngine


@pytest.mark.asyncio
async def test_oracle_engine(db_session):
    scan_id = "test_scan_123"
    engine = OracleEngine(db_session)
    oracles = await engine.generate_oracles(
        scan_id=scan_id,
        target_name="process_payment",
        test_type="UNIT_TEST",
    )

    assert len(oracles) > 0
    types = [o.oracle_type.value for o in oracles]
    assert "RETURN_VALUE" in types
    assert "EXCEPTION" in types
