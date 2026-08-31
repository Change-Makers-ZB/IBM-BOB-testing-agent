"""ControlFlowAnalysisStage — Phase 5 pipeline stage executing CFG construction."""

from __future__ import annotations

import time
import uuid
from typing import Any

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.controlflow.cfg_builder import CFGBuilder
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.controlflow.loop_analyzer import LoopAnalyzer
from app.analysis.controlflow.metrics import MetricsCalculator
from app.models.ast_node import ASTNode
from app.models.symbol import Symbol, SymbolKind
from app.repositories.cfg_repository import CFGRepository
from app.repositories.symbol_repository import SymbolRepository

log = structlog.get_logger(__name__)


class ControlFlowAnalysisStage:
    """Scan pipeline stage that constructs Control Flow Graphs for all executable units."""

    EXECUTABLE_KINDS = {
        SymbolKind.FUNCTION.value,
        SymbolKind.METHOD.value,
        SymbolKind.CONSTRUCTOR.value,
    }

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = CFGRepository(session)
        self.symbol_repo = SymbolRepository(session)
        self.builder = CFGBuilder()
        self.loop_analyzer = LoopAnalyzer()
        self.metrics_calculator = MetricsCalculator()

    async def execute(self, scan_id: uuid.UUID) -> dict[str, Any]:
        t0 = time.perf_counter()
        sid = str(scan_id)
        log.info("control_flow_stage_started", scan_id=sid)

        # 1. Fetch symbols from Phase 3
        symbols, _ = await self.symbol_repo.search_symbols(scan_id=scan_id, limit=5000)
        executable_symbols = [s for s in symbols if s.symbol_kind in self.EXECUTABLE_KINDS]

        # 2. Fetch AST nodes per file from Phase 2
        file_ids = list({s.file_id for s in symbols})
        node_stmt = select(ASTNode).where(ASTNode.file_id.in_(file_ids or [""]))
        res = await self.session.execute(node_stmt)
        db_nodes = list(res.scalars().all())

        ast_nodes_by_file: dict[str, list[ASTNodeRecord]] = {}
        node_id_to_record: dict[str, ASTNodeRecord] = {}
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
            node_id_to_record[n.id] = rec

        file_languages = {s.file_id: s.language for s in symbols}

        # 3. Build CFG per executable symbol
        built_cfgs: list[InMemCFG] = []
        for sym in executable_symbols:
            file_nodes = ast_nodes_by_file.get(sym.file_id, [])
            unit_node = node_id_to_record.get(sym.declaration_node_id) if sym.declaration_node_id else None

            # Fallback synthetic unit node if exact node_id not linked
            if not unit_node:
                unit_node = ASTNodeRecord(
                    id=sym.id,
                    parser_run_id="",
                    file_id=sym.file_id,
                    language=sym.language,
                    node_type="function_definition",
                    named=True,
                    field_name=None,
                    parent_id=None,
                    sibling_index=0,
                    depth=1,
                    start_byte=0,
                    end_byte=100,
                    start_line=sym.start_line,
                    start_column=sym.start_column,
                    end_line=sym.end_line,
                    end_column=sym.end_column,
                    text_hash=None,
                    is_error=False,
                    is_missing=False,
                )

            lang = file_languages.get(sym.file_id, sym.language)
            cfg = self.builder.build_cfg(
                scan_id=sid,
                file_id=sym.file_id,
                symbol_id=sym.id,
                name=sym.name,
                unit_node=unit_node,
                all_file_nodes=file_nodes,
                language=lang,
            )

            # Analyze loops and metrics
            self.loop_analyzer.analyze_loops(cfg)
            self.metrics_calculator.calculate_metrics(cfg)

            built_cfgs.append(cfg)

        # 4. Batch persist to database
        await self.repo.save_cfgs(built_cfgs)

        elapsed = time.perf_counter() - t0
        log.info(
            "control_flow_stage_completed",
            scan_id=sid,
            total_cfgs=len(built_cfgs),
            duration_s=round(elapsed, 3),
        )

        return {
            "scan_id": sid,
            "total_cfgs": len(built_cfgs),
            "duration_seconds": elapsed,
        }
