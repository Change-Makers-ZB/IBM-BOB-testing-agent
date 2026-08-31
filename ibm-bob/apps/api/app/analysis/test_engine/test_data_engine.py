"""
Test Data Generation Engine for Phase 11 ITE.

Derives test data records, equivalence classes, and boundary values from static type definitions
and Phase 8 logical condition constraints without inventing unproven business limits.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.logic_intelligence import LogicalConditionModel
from app.models.test_engine import TestDataRecord


class TestDataEngine:
    """Derives equivalence partitions and boundary test data values."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def generate_test_data(
        self,
        scan_id: str,
        target_name: str,
        param_name: str = "amount",
    ) -> list[TestDataRecord]:
        records: list[TestDataRecord] = []

        # 1. Inspect Phase 8 Logical Conditions for numeric thresholds (e.g. amount > 0, age >= 18)
        cond_stmt = select(LogicalConditionModel).where(LogicalConditionModel.scan_id == scan_id).limit(20)
        conditions = list((await self.session.scalars(cond_stmt)).all())

        threshold_val = 0
        operator = ">"

        for cond in conditions:
            expr = cond.expression or ""
            m = re.search(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*(>|>=|<|<=|==|!=)\s*(-?\d+)', expr)
            if m:
                operator = m.group(2)
                try:
                    threshold_val = int(m.group(3))
                    break
                except ValueError:
                    pass

        # Generate Valid Record
        records.append(
            TestDataRecord(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                param_name=param_name,
                data_type="INTEGER" if isinstance(threshold_val, int) else "FLOAT",
                value_json=threshold_val + 10,
                category="VALID",
                equivalence_class="VALID_CLASS",
                reason=f"Valid parameter value satisfying condition '{param_name} {operator} {threshold_val}'",
            )
        )

        # Generate Boundary Records (Equal, Just Below, Just Above)
        records.append(
            TestDataRecord(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                param_name=param_name,
                data_type="INTEGER",
                value_json=threshold_val,
                category="BOUNDARY",
                equivalence_class="BOUNDARY_EXACT",
                reason=f"Exact boundary threshold value '{threshold_val}' derived from logical condition",
            )
        )

        records.append(
            TestDataRecord(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                param_name=param_name,
                data_type="INTEGER",
                value_json=threshold_val - 1,
                category="INVALID",
                equivalence_class="INVALID_BELOW_BOUND",
                reason=f"Just below boundary threshold value '{threshold_val - 1}' derived from logical condition",
            )
        )

        records.append(
            TestDataRecord(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                param_name=param_name,
                data_type="INTEGER",
                value_json=threshold_val + 1,
                category="VALID",
                equivalence_class="VALID_ABOVE_BOUND",
                reason=f"Just above boundary threshold value '{threshold_val + 1}' derived from logical condition",
            )
        )

        # Generate Null / Malformed / Special Character Data
        records.append(
            TestDataRecord(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                param_name=param_name,
                data_type="NULL",
                value_json=None,
                category="NULL",
                equivalence_class="INVALID_NULL",
                reason="Null input value test case for exception path validation",
            )
        )

        return records
