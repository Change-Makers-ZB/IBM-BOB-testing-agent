"""
ASTRepository — Database query layer for Phase 2 AST data.

Handles bulk persistence of ParserRun, ASTNode, ASTDiagnostic, ProgramEntity,
and ASTMetric records, as well as queries for API endpoints.
"""

from __future__ import annotations

import uuid
from typing import Any

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ast_diagnostic import ASTDiagnostic
from app.models.ast_metric import ASTMetric
from app.models.ast_node import ASTNode
from app.models.file_record import FileRecord
from app.models.parser_run import ParserRun
from app.models.program_entity import ProgramEntity

log = structlog.get_logger(__name__)


class ASTRepository:
    """DB Repository for AST / CST models."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ─────────────────────────────────────────────────────────────────────────
    # Persistence Operations
    # ─────────────────────────────────────────────────────────────────────────

    async def create_parser_run(self, run: ParserRun) -> ParserRun:
        """Add a single ParserRun to the session."""
        self._session.add(run)
        return run

    async def bulk_create_ast_nodes(self, nodes: list[ASTNode], chunk_size: int = 1000) -> None:
        """Bulk insert AST nodes in chunks."""
        if not nodes:
            return
        for i in range(0, len(nodes), chunk_size):
            chunk = nodes[i : i + chunk_size]
            self._session.add_all(chunk)
            await self._session.flush()

    async def bulk_create_diagnostics(self, diagnostics: list[ASTDiagnostic]) -> None:
        """Bulk insert diagnostics."""
        if not diagnostics:
            return
        self._session.add_all(diagnostics)

    async def bulk_create_entities(self, entities: list[ProgramEntity]) -> None:
        """Bulk insert program entities."""
        if not entities:
            return
        self._session.add_all(entities)

    async def create_ast_metric(self, metric: ASTMetric) -> ASTMetric:
        """Add a single ASTMetric record."""
        self._session.add(metric)
        return metric

    # ─────────────────────────────────────────────────────────────────────────
    # Query Operations
    # ─────────────────────────────────────────────────────────────────────────

    async def get_summary_for_scan(self, scan_id: uuid.UUID) -> dict[str, Any]:
        """Aggregate summary metrics for a given scan."""
        str_scan_id = str(scan_id)

        # Query metrics aggregate
        stmt = select(
            func.count(ASTMetric.id).label("parsed_files"),
            func.coalesce(func.sum(ASTMetric.ast_node_count), 0).label("total_ast_nodes"),
            func.coalesce(func.sum(ASTMetric.function_count), 0).label("total_functions"),
            func.coalesce(func.sum(ASTMetric.class_count), 0).label("total_classes"),
            func.coalesce(func.sum(ASTMetric.import_count), 0).label("total_imports"),
            func.coalesce(func.sum(ASTMetric.export_count), 0).label("total_exports"),
            func.coalesce(func.sum(ASTMetric.error_node_count), 0).label("total_syntax_errors"),
        ).where(ASTMetric.scan_id == str_scan_id)

        res = (await self._session.execute(stmt)).first()

        # Query status counts from parser_runs
        status_stmt = select(
            ParserRun.status,
            func.count(ParserRun.id),
        ).where(ParserRun.scan_id == str_scan_id).group_by(ParserRun.status)

        status_rows = (await self._session.execute(status_stmt)).all()
        status_map = {row[0]: row[1] for row in status_rows}

        failed_files = status_map.get("failed", 0)
        unsupported_files = status_map.get("unsupported", 0)

        # Parse duration total
        dur_stmt = select(
            func.coalesce(func.sum(ParserRun.parse_duration_ms), 0.0)
        ).where(ParserRun.scan_id == str_scan_id)

        parse_duration_ms = (await self._session.execute(dur_stmt)).scalar() or 0.0

        return {
            "scan_id": str_scan_id,
            "parsed_files": res.parsed_files if res else 0,
            "failed_files": failed_files,
            "unsupported_files": unsupported_files,
            "total_ast_nodes": int(res.total_ast_nodes if res else 0),
            "total_functions": int(res.total_functions if res else 0),
            "total_classes": int(res.total_classes if res else 0),
            "total_imports": int(res.total_imports if res else 0),
            "total_exports": int(res.total_exports if res else 0),
            "total_syntax_errors": int(res.total_syntax_errors if res else 0),
            "parse_duration_seconds": round(parse_duration_ms / 1000.0, 3),
        }

    async def get_parser_status_for_scan(self, scan_id: uuid.UUID) -> list[dict[str, Any]]:
        """Get per-language parser status breakdown for a scan."""
        str_scan_id = str(scan_id)

        stmt = select(
            ParserRun.language,
            ParserRun.parser_name,
            ParserRun.parser_version,
            ParserRun.status,
            func.count(ParserRun.id).label("file_count"),
            func.coalesce(func.sum(ParserRun.error_node_count), 0).label("error_count"),
        ).where(ParserRun.scan_id == str_scan_id).group_by(
            ParserRun.language, ParserRun.parser_name, ParserRun.parser_version, ParserRun.status
        )

        rows = (await self._session.execute(stmt)).all()
        result = []
        for row in rows:
            lang, pname, pver, status, fcount, ecount = row
            level = 1
            if pname in ("tree-sitter-html", "tree-sitter-css", "stdlib-json", "pyyaml", "sqlglot"):
                level = 2
            elif pname == "regex-markdown":
                level = 3

            result.append({
                "language": lang,
                "parser_level": level,
                "parser_name": pname,
                "parser_version": pver,
                "status": status,
                "file_count": fcount,
                "parsed_count": fcount if status in ("success", "success_with_errors") else 0,
                "failed_count": fcount if status == "failed" else 0,
                "error_count": int(ecount),
            })
        return result

    async def get_parser_run_by_file(self, file_id: uuid.UUID) -> ParserRun | None:
        """Get the ParserRun for a specific file record."""
        stmt = select(ParserRun).where(ParserRun.file_id == str(file_id))
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def get_file_ast_nodes(self, file_id: uuid.UUID) -> list[ASTNode]:
        """Get all AST nodes for a file ordered by depth and sibling index."""
        stmt = (
            select(ASTNode)
            .where(ASTNode.file_id == str(file_id))
            .order_by(ASTNode.depth, ASTNode.sibling_index)
        )
        return list((await self._session.execute(stmt)).scalars().all())

    async def get_file_entities(
        self,
        file_id: uuid.UUID,
        entity_type: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[ProgramEntity], int]:
        """Get paginated program entities for a file."""
        str_file_id = str(file_id)
        base_query = select(ProgramEntity).where(ProgramEntity.file_id == str_file_id)
        count_query = select(func.count(ProgramEntity.id)).where(ProgramEntity.file_id == str_file_id)

        if entity_type:
            base_query = base_query.where(ProgramEntity.entity_type == entity_type)
            count_query = count_query.where(ProgramEntity.entity_type == entity_type)

        base_query = base_query.order_by(ProgramEntity.start_line).limit(limit).offset(offset)

        total = (await self._session.execute(count_query)).scalar() or 0
        items = (await self._session.execute(base_query)).scalars().all()

        return list(items), total

    async def get_file_diagnostics(self, file_id: uuid.UUID) -> list[ASTDiagnostic]:
        """Get all diagnostics for a file."""
        stmt = (
            select(ASTDiagnostic)
            .where(ASTDiagnostic.file_id == str(file_id))
            .order_by(ASTDiagnostic.start_line)
        )
        return list((await self._session.execute(stmt)).scalars().all())

    async def get_entity_by_id(self, entity_id: str) -> ProgramEntity | None:
        """Get a single program entity by ID."""
        stmt = select(ProgramEntity).where(ProgramEntity.id == entity_id)
        return (await self._session.execute(stmt)).scalar_one_or_none()
