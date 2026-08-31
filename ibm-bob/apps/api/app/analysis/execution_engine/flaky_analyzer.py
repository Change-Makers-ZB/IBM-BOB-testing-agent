"""
Flaky Test Analyzer for Phase 12 STERE.

Tracks test outcome variance across repeated executions to identify non-deterministic flaky tests.
"""

from __future__ import annotations

import uuid
from typing import Any

from app.models.execution_engine import FlakyTestRecord


class FlakyTestAnalyzer:
    """Detects flaky test behaviors across executions."""

    __test__ = False

    def analyze_flakiness(
        self,
        *,
        scan_id: str,
        test_name: str,
        execution_count: int,
        pass_count: int,
        fail_count: int,
    ) -> FlakyTestRecord:
        tot = max(1, execution_count)
        min_out = min(pass_count, fail_count)
        score = (min_out / tot) if tot > 1 else 0.0
        is_flaky = score >= 0.15 or (pass_count > 0 and fail_count > 0)

        patterns = []
        if is_flaky:
            patterns.append("Nondeterministic outcome variance across equivalent executions")
            if fail_count > 0:
                patterns.append("Timing or shared state sensitivity detected")

        return FlakyTestRecord(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            test_name=test_name,
            execution_count=execution_count,
            pass_count=pass_count,
            fail_count=fail_count,
            flakiness_score=score,
            is_flaky=is_flaky,
            failure_patterns=patterns,
        )
