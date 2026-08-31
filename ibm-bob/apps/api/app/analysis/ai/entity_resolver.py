"""
Entity Resolution Module for Phase 9 ACRE.

Resolves entity strings against database records (Files, Symbols, Functions, CFGs,
Logic Findings, Knowledge Graph Nodes). Returns AMBIGUOUS_ENTITY if multiple matches occur.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.file_record import FileRecord
from app.models.knowledge_graph import KnowledgeGraphNode
from app.models.logic_intelligence import LogicFinding
from app.models.symbol import Symbol


@dataclass
class ResolvedEntity:
    """A resolved database entity record bound to a query string."""

    query_str: str
    entity_type: str  # SYMBOL, FILE, FINDING, KG_NODE
    entity_id: str
    name: str
    file_path: str | None = None
    confidence: float = 1.0
    is_ambiguous: bool = False
    candidates: list[dict[str, Any]] = field(default_factory=list)


class EntityResolver:
    """Resolves raw entity names against static analysis database records."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def resolve_entities(self, scan_id: str, raw_entities: list[str]) -> list[ResolvedEntity]:
        resolved_results: list[ResolvedEntity] = []

        for item in raw_entities:
            clean_item = item.strip()
            if not clean_item:
                continue

            # 1. Check Exact & Partial Symbol Matches
            sym_stmt = select(Symbol).where(
                Symbol.scan_id == scan_id,
                Symbol.name.ilike(f"%{clean_item}%")
            )
            sym_res = await self.session.scalars(sym_stmt)
            matching_symbols = list(sym_res.all())

            # 2. Check File Record Matches
            file_stmt = select(FileRecord).where(
                FileRecord.scan_id == scan_id,
                FileRecord.relative_path.ilike(f"%{clean_item}%")
            )
            file_res = await self.session.scalars(file_stmt)
            matching_files = list(file_res.all())

            # 3. Check Logic Finding Matches
            finding_stmt = select(LogicFinding).where(
                LogicFinding.scan_id == scan_id,
                LogicFinding.rule_id.ilike(f"%{clean_item}%")
            )
            finding_res = await self.session.scalars(finding_stmt)
            matching_findings = list(finding_res.all())

            # Check for ambiguity if multiple distinct symbols exist
            total_matches = len(matching_symbols) + len(matching_files) + len(matching_findings)

            if total_matches > 1 and len(matching_symbols) > 1:
                # Ambiguous symbol match
                candidates = [
                    {"id": s.id, "name": s.name, "kind": s.symbol_kind, "file_path": s.file_path}
                    for s in matching_symbols
                ]
                resolved_results.append(
                    ResolvedEntity(
                        query_str=clean_item,
                        entity_type="SYMBOL",
                        entity_id="AMBIGUOUS_ENTITY",
                        name=clean_item,
                        confidence=0.5,
                        is_ambiguous=True,
                        candidates=candidates,
                    )
                )
            elif matching_symbols:
                s = matching_symbols[0]
                resolved_results.append(
                    ResolvedEntity(
                        query_str=clean_item,
                        entity_type="SYMBOL",
                        entity_id=s.id,
                        name=s.name,
                        file_path=s.file_path,
                        confidence=1.0,
                    )
                )
            elif matching_files:
                f = matching_files[0]
                resolved_results.append(
                    ResolvedEntity(
                        query_str=clean_item,
                        entity_type="FILE",
                        entity_id=f.id,
                        name=f.relative_path,
                        file_path=f.relative_path,
                        confidence=1.0,
                    )
                )
            elif matching_findings:
                lf = matching_findings[0]
                resolved_results.append(
                    ResolvedEntity(
                        query_str=clean_item,
                        entity_type="FINDING",
                        entity_id=lf.id,
                        name=lf.rule_id,
                        confidence=1.0,
                    )
                )
            else:
                # Unresolved fallback entity
                resolved_results.append(
                    ResolvedEntity(
                        query_str=clean_item,
                        entity_type="UNKNOWN",
                        entity_id="UNKNOWN",
                        name=clean_item,
                        confidence=0.0,
                    )
                )

        return resolved_results
