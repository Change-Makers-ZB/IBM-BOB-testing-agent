"""SymbolRepository — database access methods for Phase 3 entities."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.dependency import Dependency
from app.models.module import Module
from app.models.scope import Scope
from app.models.symbol import Symbol
from app.models.symbol_declaration import SymbolDeclaration
from app.models.symbol_reference import SymbolReference


class SymbolRepository:
    """Async repository for modules, scopes, symbols, references, and dependencies."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def bulk_create_modules(self, modules: list[Module]) -> None:
        if modules:
            self.session.add_all(modules)
            await self.session.flush()

    async def bulk_create_scopes(self, scopes: list[Scope]) -> None:
        if scopes:
            self.session.add_all(scopes)
            await self.session.flush()

    async def bulk_create_symbols(self, symbols: list[Symbol]) -> None:
        if symbols:
            self.session.add_all(symbols)
            await self.session.flush()

    async def bulk_create_declarations(self, decls: list[SymbolDeclaration]) -> None:
        if decls:
            self.session.add_all(decls)
            await self.session.flush()

    async def bulk_create_references(self, refs: list[SymbolReference]) -> None:
        if refs:
            self.session.add_all(refs)
            await self.session.flush()

    async def bulk_create_dependencies(self, deps: list[Dependency]) -> None:
        if deps:
            self.session.add_all(deps)
            await self.session.flush()

    async def get_symbol_by_id(self, symbol_id: str) -> Symbol | None:
        res = await self.session.execute(select(Symbol).where(Symbol.id == symbol_id))
        return res.scalar_one_or_none()

    async def search_symbols(
        self,
        scan_id: uuid.UUID,
        query: str | None = None,
        symbol_kind: str | None = None,
        language: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[Sequence[Symbol], int]:
        stmt = select(Symbol).where(Symbol.scan_id == str(scan_id))

        if query:
            stmt = stmt.where(
                (Symbol.name.ilike(f"%{query}%")) | (Symbol.qualified_name.ilike(f"%{query}%"))
            )
        if symbol_kind:
            stmt = stmt.where(Symbol.symbol_kind == symbol_kind)
        if language:
            stmt = stmt.where(Symbol.language == language)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = stmt.offset(offset).limit(limit)
        res = await self.session.execute(stmt)
        return res.scalars().all(), total

    async def get_symbol_references(
        self, symbol_id: str, limit: int = 50, offset: int = 0
    ) -> list[SymbolReference]:
        stmt = select(SymbolReference).where(SymbolReference.resolved_symbol_id == symbol_id).offset(offset).limit(limit)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def list_modules(self, scan_id: uuid.UUID) -> list[Module]:
        stmt = select(Module).where(Module.scan_id == str(scan_id))
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def list_dependencies(self, scan_id: uuid.UUID) -> list[Dependency]:
        stmt = select(Dependency).where(Dependency.scan_id == str(scan_id))
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_resolution_summary(self, scan_id: uuid.UUID) -> dict:
        total_syms = (await self.session.execute(select(func.count(Symbol.id)).where(Symbol.scan_id == str(scan_id)))).scalar_one()
        total_refs = (await self.session.execute(select(func.count(SymbolReference.id)).where(SymbolReference.scan_id == str(scan_id)))).scalar_one()
        resolved_refs = (await self.session.execute(select(func.count(SymbolReference.id)).where(SymbolReference.scan_id == str(scan_id), SymbolReference.resolution_status == "resolved"))).scalar_one()
        unresolved_refs = (await self.session.execute(select(func.count(SymbolReference.id)).where(SymbolReference.scan_id == str(scan_id), SymbolReference.resolution_status == "unresolved"))).scalar_one()
        external_refs = (await self.session.execute(select(func.count(SymbolReference.id)).where(SymbolReference.scan_id == str(scan_id), SymbolReference.resolution_status == "external"))).scalar_one()

        rate = round((resolved_refs / total_refs * 100.0), 2) if total_refs > 0 else 100.0

        return {
            "scan_id": str(scan_id),
            "total_symbols": total_syms,
            "total_references": total_refs,
            "resolved_references": resolved_refs,
            "unresolved_references": unresolved_refs,
            "external_references": external_refs,
            "resolution_rate_percentage": rate,
        }
