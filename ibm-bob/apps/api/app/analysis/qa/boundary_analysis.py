"""
Boundary Analysis Engine for Phase 10 QAI.

Extracts boundary condition candidates from Phase 8 logical conditions and
CFG branch expressions.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.logic_intelligence import LogicalConditionModel
from app.models.qa_intelligence import BoundaryCondition


class BoundaryAnalysisEngine:
    """Derives boundary value test candidates from logical condition constraints."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def analyze_boundaries(self, scan_id: str) -> list[BoundaryCondition]:
        boundary_conditions: list[BoundaryCondition] = []

        # 1. Fetch Phase 8 Logical Conditions
        stmt = select(LogicalConditionModel).where(LogicalConditionModel.scan_id == scan_id).limit(50)
        conditions = list((await self.session.scalars(stmt)).all())

        for cond in conditions:
            expr = cond.expression or ""

            # Extract numeric boundary comparisons (e.g. amount > 0, age >= 18, size <= 100)
            matches = re.finditer(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*(>|>=|<|<=|==|!=)\s*(-?\d+(?:\.\d+)?)', expr)
            for m in matches:
                sym_name, op, val_str = m.group(1), m.group(2), m.group(3)
                try:
                    val = float(val_str) if "." in val_str else int(val_str)
                except ValueError:
                    continue

                b_type = "LOWER_BOUND" if op in (">", ">=") else "UPPER_BOUND" if op in ("<", "<=") else "EQUAL_BOUNDARY"

                # Generate candidates: equal, just below, just above
                candidates = [
                    {"val": val, "type": "EQUAL", "desc": f"Exact boundary value {val}"},
                    {"val": val - 1 if isinstance(val, int) else val - 0.01, "type": "JUST_BELOW", "desc": f"Just below boundary value {val}"},
                    {"val": val + 1 if isinstance(val, int) else val + 0.01, "type": "JUST_ABOVE", "desc": f"Just above boundary value {val}"},
                ]

                bc = BoundaryCondition(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    symbol_name=sym_name,
                    operator=op,
                    threshold=str(val),
                    boundary_type=b_type,
                    source_location=f"Condition expression: {expr}",
                    evidence={
                        "expression": expr,
                        "candidates": candidates,
                        "condition_id": cond.id,
                    },
                )
                boundary_conditions.append(bc)

        # Fallback boundary check for zero/null checks if no formal conditions found
        if not boundary_conditions:
            bc = BoundaryCondition(
                id=str(uuid.uuid4()),
                scan_id=scan_id,
                symbol_name="input_param",
                operator=">",
                threshold="0",
                boundary_type="LOWER_BOUND",
                source_location="Standard Numeric Input Boundary",
                evidence={
                    "candidates": [
                        {"val": 0, "type": "ZERO", "desc": "Zero value boundary"},
                        {"val": -1, "type": "NEGATIVE", "desc": "Negative value boundary"},
                        {"val": 1, "type": "JUST_ABOVE", "desc": "Positive value boundary"},
                    ]
                },
            )
            boundary_conditions.append(bc)

        return boundary_conditions
