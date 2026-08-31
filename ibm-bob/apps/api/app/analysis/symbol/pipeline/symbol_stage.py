"""SymbolAnalysisStage — scan pipeline stage for Phase 3 Symbol Intelligence Engine."""

from __future__ import annotations

import uuid
from typing import Any

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ast.normalization.entity_extractor import RawEntity
from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.symbol.resolution_engine import SymbolResolutionEngine
from app.models.ast_node import ASTNode
from app.models.dependency import Dependency
from app.models.file_record import FileRecord
from app.models.module import Module
from app.models.program_entity import ProgramEntity
from app.models.scope import Scope
from app.models.symbol import Symbol
from app.models.symbol_declaration import SymbolDeclaration
from app.models.symbol_reference import SymbolReference
from app.repositories.symbol_repository import SymbolRepository

log = structlog.get_logger(__name__)


class SymbolAnalysisStage:
    """Scan pipeline stage for Phase 3 symbol intelligence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.engine = SymbolResolutionEngine()
        self.sym_repo = SymbolRepository(session)

    async def execute(self, scan_id: uuid.UUID) -> None:
        """Run Phase 3 symbol analysis for all parsed files in scan_id."""
        log.info("symbol_stage_started", scan_id=str(scan_id))

        # Fetch files
        file_res = await self.session.execute(
            select(FileRecord).where(FileRecord.scan_id == str(scan_id))
        )
        files = list(file_res.scalars().all())

        files_payload: list[dict[str, Any]] = []

        for f in files:
            # Fetch entities for file
            ent_res = await self.session.execute(
                select(ProgramEntity).where(ProgramEntity.file_id == f.id)
            )
            db_ents = list(ent_res.scalars().all())
            raw_ents = [
                RawEntity(
                    entity_type=e.entity_type,
                    name=e.name,
                    qualified_name=e.qualified_name,
                    start_byte=e.start_byte,
                    end_byte=e.end_byte,
                    start_line=e.start_line,
                    start_column=e.start_column,
                    end_line=e.end_line,
                    end_column=e.end_column,
                    parent_qualified_name=None,
                    metadata=e.entity_metadata or {},
                )
                for e in db_ents
            ]

            # Fetch AST nodes for file
            node_res = await self.session.execute(
                select(ASTNode).where(ASTNode.file_id == f.id)
            )
            db_nodes = list(node_res.scalars().all())
            raw_nodes = [
                ASTNodeRecord(
                    id=n.id,
                    parser_run_id=n.parser_run_id,
                    file_id=n.file_id,
                    language=n.language,
                    node_type=n.node_type,
                    named=n.named,
                    field_name=n.field_name,
                    text_hash=n.text_hash,
                    is_error=n.is_error,
                    is_missing=n.is_missing,
                    depth=n.depth,
                    sibling_index=n.sibling_index,
                    parent_id=n.parent_id,
                    start_byte=n.start_byte,
                    end_byte=n.end_byte,
                    start_line=n.start_line,
                    start_column=n.start_column,
                    end_line=n.end_line,
                    end_column=n.end_column,
                )
                for n in db_nodes
            ]

            files_payload.append({
                "file_id": f.id,
                "relative_path": f.relative_path,
                "language": f.language or "unknown",
                "ast_nodes": raw_nodes,
                "entities": raw_ents,
            })

        # Run resolution engine
        result = self.engine.analyze_scan(scan_id=str(scan_id), files_payload=files_payload)

        # Persist DB records
        db_modules = [
            Module(
                id=m.id,
                scan_id=m.scan_id,
                file_id=m.file_id,
                module_name=m.module_name,
                qualified_name=m.qualified_name,
                language=m.language,
                package=m.package,
                namespace=m.namespace,
                path=m.path,
                parent_module_id=m.parent_module_id,
                module_metadata=m.metadata,
            )
            for m in result.modules
        ]
        await self.sym_repo.bulk_create_modules(db_modules)

        db_scopes = [
            Scope(
                id=s.id,
                scan_id=s.scan_id,
                file_id=s.file_id,
                parent_scope_id=s.parent_scope_id,
                scope_type=s.scope_type,
                owner_symbol_id=s.owner_symbol_id,
                start_line=s.start_line,
                start_column=s.start_column,
                end_line=s.end_line,
                end_column=s.end_column,
                depth=s.depth,
                scope_metadata=s.metadata,
            )
            for s in result.scopes
        ]
        await self.sym_repo.bulk_create_scopes(db_scopes)

        db_symbols = [
            Symbol(
                id=s.id,
                scan_id=s.scan_id,
                file_id=s.file_id,
                scope_id=s.scope_id,
                name=s.name,
                qualified_name=s.qualified_name,
                symbol_kind=s.symbol_kind,
                language=s.language,
                declaration_node_id=s.declaration_node_id,
                parent_symbol_id=s.parent_symbol_id,
                visibility=s.visibility,
                is_exported=s.is_exported,
                is_imported=s.is_imported,
                is_external=s.is_external,
                start_byte=s.start_byte,
                end_byte=s.end_byte,
                start_line=s.start_line,
                start_column=s.start_column,
                end_line=s.end_line,
                end_column=s.end_column,
                symbol_metadata=s.metadata,
            )
            for s in result.symbols
        ]
        await self.sym_repo.bulk_create_symbols(db_symbols)

        db_decls = [
            SymbolDeclaration(
                id=d.id,
                scan_id=d.scan_id,
                symbol_id=d.symbol_id,
                file_id=d.file_id,
                node_id=d.node_id,
                scope_id=d.scope_id,
                name=d.name,
                declaration_kind=d.declaration_kind,
                start_byte=d.start_byte,
                end_byte=d.end_byte,
                start_line=d.start_line,
                start_column=d.start_column,
                end_line=d.end_line,
                end_column=d.end_column,
                modifiers=d.modifiers,
                declaration_metadata=d.metadata,
            )
            for d in result.declarations
        ]
        await self.sym_repo.bulk_create_declarations(db_decls)

        db_refs = [
            SymbolReference(
                id=r.id,
                scan_id=r.scan_id,
                file_id=r.file_id,
                node_id=r.node_id,
                scope_id=r.scope_id,
                source_text=r.source_text,
                referenced_name=r.referenced_name,
                reference_kind=r.reference_kind,
                start_line=r.start_line,
                start_column=r.start_column,
                end_line=r.end_line,
                end_column=r.end_column,
                resolution_status=r.resolution_status,
                resolved_symbol_id=r.resolved_symbol_id,
                resolution_reason=r.resolution_reason,
                candidate_count=r.candidate_count,
                candidates_json=r.candidates_json,
                reference_metadata=r.metadata,
            )
            for r in result.references
        ]
        await self.sym_repo.bulk_create_references(db_refs)

        db_deps = [
            Dependency(
                id=dp.id,
                scan_id=dp.scan_id,
                source_module_id=dp.source_module_id,
                target_module_id=dp.target_module_id,
                dependency_type=dp.dependency_type,
                source_reference_id=dp.source_reference_id,
                imported_symbol=dp.imported_symbol,
                alias=dp.alias,
                confidence=dp.confidence,
                resolution_status=dp.resolution_status,
                dependency_metadata=dp.metadata,
            )
            for dp in result.dependencies
        ]
        await self.sym_repo.bulk_create_dependencies(db_deps)

        log.info(
            "symbol_stage_completed",
            scan_id=str(scan_id),
            symbols=len(result.symbols),
            references=len(result.references),
            modules=len(result.modules),
            dependencies=len(result.dependencies),
            cycles=len(result.cycles),
            duration_ms=result.duration_ms,
        )
