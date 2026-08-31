"""
Requirement Intelligence Engine for Phase 10 QAI.

Extracts, catalogs, and maps requirements from documentation, OpenAPI specs,
code comments, and user inputs to code entities and logic findings.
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
    Requirement,
    RequirementSourceType,
    RequirementTrace,
    RequirementType,
    TraceabilityRelType,
)
from app.models.symbol import Symbol


class RequirementEngine:
    """Discovers requirements and builds requirement-to-code traceability links."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def extract_and_map_requirements(self, scan_id: str) -> tuple[list[Requirement], list[RequirementTrace]]:
        requirements: list[Requirement] = []
        traces: list[RequirementTrace] = []

        # 1. Fetch File Records & Symbols
        files_stmt = select(FileRecord).where(FileRecord.scan_id == scan_id)
        files = list((await self.session.scalars(files_stmt)).all())

        symbols_stmt = select(Symbol).where(Symbol.scan_id == scan_id).limit(100)
        symbols = list((await self.session.scalars(symbols_stmt)).all())

        # 2. Extract Code-Derived & OpenAPI Requirements
        for fr in files:
            rpath = fr.relative_path.lower()

            # OpenAPI / API spec requirement
            if "openapi" in rpath or "swagger" in rpath or "api" in rpath:
                req_obj = Requirement(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    source=fr.relative_path,
                    source_type=RequirementSourceType.API_SPEC,
                    requirement_type=RequirementType.API,
                    title=f"API Contract Requirement: {fr.relative_path}",
                    description=f"REST API contract specification derived from {fr.relative_path}",
                    priority="HIGH",
                    category="API Contract",
                    acceptance_criteria=[
                        "Endpoint accepts valid request parameters and headers",
                        "Returns valid JSON payload schema and expected status codes",
                        "Returns standard error responses for invalid payloads",
                    ],
                )
                requirements.append(req_obj)

                # Link requirement to file
                traces.append(
                    RequirementTrace(
                        id=str(uuid.uuid4()),
                        scan_id=scan_id,
                        requirement_id=req_obj.id,
                        file_path=fr.relative_path,
                        relationship_type=TraceabilityRelType.IMPLEMENTED_BY,
                        confidence=MappingConfidence.EXACT,
                        evidence={"reason": "Direct API specification file match"},
                    )
                )

            # README / Documentation requirement
            elif "readme" in rpath or "doc" in rpath:
                req_obj = Requirement(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    source=fr.relative_path,
                    source_type=RequirementSourceType.README,
                    requirement_type=RequirementType.FUNCTIONAL,
                    title=f"System Specification Requirement: {fr.relative_path}",
                    description=f"System operation specification derived from documentation file {fr.relative_path}",
                    priority="MEDIUM",
                    category="Documentation",
                    acceptance_criteria=[
                        "System satisfies advertised feature workflow",
                        "Configuration options initialize correctly",
                    ],
                )
                requirements.append(req_obj)

        # 3. Create Default Functional Requirements for Key Module Symbols if none found
        if not requirements and symbols:
            top_symbols = [s for s in symbols if getattr(s, "symbol_kind", getattr(s, "kind", "")) in ("function", "class", "method")][:5]
            for s in top_symbols:
                req_obj = Requirement(
                    id=str(uuid.uuid4()),
                    scan_id=scan_id,
                    source=s.file_path,
                    source_type=RequirementSourceType.CODE_DERIVED,
                    requirement_type=RequirementType.FUNCTIONAL,
                    title=f"Functional Behavior Requirement for {s.name}",
                    description=f"Core functional requirement derived from static code declaration of symbol {s.name} in {s.file_path}",
                    priority="HIGH",
                    category="Core Logic",
                    acceptance_criteria=[
                        f"Symbol {s.name} executes without unhandled exceptions",
                        f"Returns valid output data type for valid input parameters",
                        "Validates boundary constraints correctly",
                    ],
                )
                requirements.append(req_obj)

                traces.append(
                    RequirementTrace(
                        id=str(uuid.uuid4()),
                        scan_id=scan_id,
                        requirement_id=req_obj.id,
                        code_entity_id=s.id,
                        file_path=s.file_path,
                        symbol_name=s.name,
                        relationship_type=TraceabilityRelType.IMPLEMENTED_BY,
                        confidence=MappingConfidence.STRONG,
                        evidence={"reason": "Derived directly from symbol declaration"},
                    )
                )

        return requirements, traces
