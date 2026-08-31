"""CallGraphAnalysisStage — scan pipeline stage for Phase 4 call graph construction."""

from __future__ import annotations

import time
import uuid
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.callgraph.call_graph_builder import CallGraphBuilder
from app.models.ast_node import ASTNode
from app.models.file_record import FileRecord
from app.models.symbol import Symbol
from app.repositories.call_graph_repository import CallGraphRepository
from app.repositories.symbol_repository import SymbolRepository
from app.analysis.ast.normalization.normalizer import ASTNodeRecord

log = structlog.get_logger(__name__)


class CallGraphAnalysisStage:
    """Scan execution pipeline stage for Phase 4 Call Graph Intelligence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.builder = CallGraphBuilder()
        self.repo = CallGraphRepository(session)
        self.symbol_repo = SymbolRepository(session)

    async def execute(self, scan_id: uuid.UUID) -> dict[str, Any]:
        t0 = time.perf_counter()
        sid = str(scan_id)
        log.info("call_graph_stage_started", scan_id=sid)

        # 1. Fetch symbols and references from Phase 3
        symbols, _ = await self.symbol_repo.search_symbols(scan_id=scan_id, limit=5000)

        from sqlalchemy import select
        from app.models.symbol_reference import SymbolReference
        ref_stmt = select(SymbolReference).where(SymbolReference.scan_id == sid)
        ref_res = await self.session.execute(ref_stmt)
        refs = list(ref_res.scalars().all())
        reference_map = {r.node_id: r.referenced_name for r in refs if r.node_id}

        # Build location map for symbols and references: (file_id, start_line, start_column) -> name
        symbol_loc_map: dict[tuple[str, int, int], str] = {}
        for r in refs:
            symbol_loc_map[(r.file_id, r.start_line, r.start_column)] = r.referenced_name
        for s in symbols:
            symbol_loc_map[(s.file_id, s.start_line, s.start_column)] = s.name

        # 2. Fetch AST nodes per file from Phase 2
        node_stmt = select(ASTNode).where(ASTNode.file_id.in_([s.file_id for s in symbols] or [""]))
        res = await self.session.execute(node_stmt)
        db_nodes = list(res.scalars().all())

        ast_nodes_by_file: dict[str, list[ASTNodeRecord]] = {}
        for n in db_nodes:
            rec = ASTNodeRecord(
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
            ast_nodes_by_file.setdefault(n.file_id, []).append(rec)

        file_languages = {s.file_id: s.language for s in symbols}

        # 3. Build Call Sites and Call Edges
        call_sites, call_edges, summary = self.builder.build_graph(
            scan_id=sid,
            symbols=symbols,
            ast_nodes_by_file=ast_nodes_by_file,
            file_languages=file_languages,
            reference_map=reference_map,
            symbol_loc_map=symbol_loc_map,
        )

        # 4. Batch persist to database
        await self.repo.save_call_sites(call_sites)
        await self.repo.save_call_edges(call_edges)

        elapsed = time.perf_counter() - t0
        log.info(
            "call_graph_stage_completed",
            scan_id=sid,
            duration_s=round(elapsed, 3),
            total_sites=summary.total_call_sites,
            total_edges=summary.total_call_edges,
        )

        return {
            "total_call_sites": summary.total_call_sites,
            "total_call_edges": summary.total_call_edges,
            "duration_s": elapsed,
        }
