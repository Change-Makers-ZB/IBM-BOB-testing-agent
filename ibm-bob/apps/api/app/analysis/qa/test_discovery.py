"""
Test Discovery Engine for Phase 10 QAI.

Discovers existing unit, integration, and API test files across test frameworks
(pytest, unittest, Jest, Vitest, JUnit, xUnit, Go testing) and links them to code targets.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.file_record import FileRecord
from app.models.qa_intelligence import (
    MappingConfidence,
    TestCase,
    TestCaseStatus,
    TestCoverageMapping,
    TestPriorityLevel,
    TestSource,
    TestType,
)
from app.models.symbol import Symbol


class TestDiscoveryEngine:
    """Discovers existing test cases and builds test-to-code coverage mappings."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def discover_tests(self, scan_id: str) -> tuple[list[TestCase], list[TestCoverageMapping]]:
        discovered_tests: list[TestCase] = []
        coverage_mappings: list[TestCoverageMapping] = []

        # 1. Fetch File Records
        files_stmt = select(FileRecord).where(FileRecord.scan_id == scan_id)
        files = list((await self.session.scalars(files_stmt)).all())

        # 2. Fetch Symbols for Mapping
        symbols_stmt = select(Symbol).where(Symbol.scan_id == scan_id).limit(100)
        symbols = list((await self.session.scalars(symbols_stmt)).all())
        symbol_map = {s.name.lower(): s for s in symbols}

        # 3. Identify Test Files
        test_file_pattern = re.compile(r'(test_.*|.*_test|.*spec)\.(py|ts|js|java|cs|go)', re.IGNORECASE)

        for fr in files:
            if test_file_pattern.search(fr.relative_path) or "/tests/" in fr.relative_path.lower() or "\\tests\\" in fr.relative_path.lower():
                # Detect framework
                ext = fr.relative_path.split(".")[-1].lower()
                framework = "pytest" if ext == "py" else "jest" if ext in ("ts", "js") else "junit" if ext == "java" else "go test"

                # Create TestCase representation
                tc = TestCase(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    title=f"Discovered Test Suite: {fr.relative_path}",
                    description=f"Existing test file discovered via framework analyzer ({framework})",
                    objective=f"Verifies functionality declared in test file {fr.relative_path}",
                    test_type=TestType.UNIT if "unit" in fr.relative_path.lower() else TestType.INTEGRATION if "integration" in fr.relative_path.lower() else TestType.FUNCTIONAL,
                    priority=TestPriorityLevel.P1,
                    source=TestSource.EXISTING,
                    status=TestCaseStatus.APPROVED,
                    file_path=fr.relative_path,
                    steps=[
                        {"sequence": 1, "action": f"Execute test suite {fr.relative_path}", "expected_result": "Passes clean with zero errors"}
                    ],
                )
                discovered_tests.append(tc)

                # Attempt heuristic link to target implementation symbol
                base_name = fr.relative_path.split("/")[-1].split("\\")[-1]
                target_name = re.sub(r'^(test_|spec_)|(_test|\.spec|\.test)$', '', base_name.split(".")[0], flags=re.IGNORECASE).lower()

                if target_name in symbol_map:
                    target_sym = symbol_map[target_name]
                    coverage_mappings.append(
                        TestCoverageMapping(
                            id=str(uuid.uuid4()),
                            scan_id=scan_id,
                            test_id=tc.id,
                            code_entity_id=target_sym.id,
                            entity_name=target_sym.name,
                            entity_type="SYMBOL",
                            mapping_type="STATIC_COVERAGE_ESTIMATE",
                            confidence=MappingConfidence.EXACT,
                        )
                    )
                else:
                    coverage_mappings.append(
                        TestCoverageMapping(
                            id=str(uuid.uuid4()),
                            scan_id=scan_id,
                            test_id=tc.id,
                            code_entity_id=fr.id,
                            entity_name=fr.relative_path,
                            entity_type="FILE",
                            mapping_type="STATIC_COVERAGE_ESTIMATE",
                            confidence=MappingConfidence.STRONG,
                        )
                    )

        return discovered_tests, coverage_mappings
