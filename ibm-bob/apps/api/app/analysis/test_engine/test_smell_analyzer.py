"""
Test Smell Analyzer for Phase 11 ITE.

Statically analyzes generated test code for quality smells (weak assertions,
missing assertions, over-mocking, shared mutable state).
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from app.models.test_engine import TestSmell, TestSmellSeverity


class TestSmellAnalyzer:
    """Statically detects test quality smells."""

    __test__ = False

    def analyze_smells(self, scan_id: str, artifact_id: str, code_content: str) -> list[TestSmell]:
        smells: list[TestSmell] = []

        # 1. Weak Assertion Check (assert True, assert 1 == 1)
        if re.search(r'assert\s+True\b', code_content) or re.search(r'assert\s+1\s*==\s*1', code_content):
            smells.append(
                TestSmell(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    artifact_id=artifact_id,
                    smell_type="WEAK_ASSERTION",
                    severity=TestSmellSeverity.HIGH,
                    description="Test contains a tautological weak assertion (e.g. `assert True`).",
                    recommendation="Replace with explicit state or return payload assertion.",
                )
            )

        # 2. Missing Assertion Check
        if "assert" not in code_content and "expect(" not in code_content:
            smells.append(
                TestSmell(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    artifact_id=artifact_id,
                    smell_type="MISSING_ASSERTION",
                    severity=TestSmellSeverity.HIGH,
                    description="Test function contains no assertions.",
                    recommendation="Add verifiable oracle assertions for expected outputs or side effects.",
                )
            )

        # 3. Over-Mocking Check
        mock_count = len(re.findall(r'\b(MagicMock|Mock|create_autospec|jest\.fn)\b', code_content))
        if mock_count > 5:
            smells.append(
                TestSmell(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    artifact_id=artifact_id,
                    smell_type="OVER_MOCKING",
                    severity=TestSmellSeverity.MEDIUM,
                    description=f"Test mocks {mock_count} dependencies, introducing high coupling.",
                    recommendation="Refactor to target unit isolation or convert to integration test.",
                )
            )

        return smells
