"""
ASTParseStage — execution stage for AST/CST code intelligence parsing.

Iterates over discovered FileRecords for a Scan, parses supported source files
using ParserRegistry, normalizes into ProgramModel, and bulk-persists AST data.
"""

from __future__ import annotations

import asyncio
import time
import uuid
from datetime import datetime, timezone

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ast.normalization.normalizer import NormalizationEngine
from app.analysis.ast.normalization.source_storage import LocalSourceStorage
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseStatus
from app.analysis.ast.pipeline.analysis_stage import AnalysisStage, StageContext, StageResult
from app.analysis.ast.registry_setup import get_parser_registry
from app.config.settings import get_settings
from app.models.ast_diagnostic import ASTDiagnostic
from app.models.ast_metric import ASTMetric
from app.models.ast_node import ASTNode
from app.models.file_record import FileRecord
from app.models.parser_run import ParserRun
from app.models.program_entity import ProgramEntity
from app.repositories.ast_repository import ASTRepository
from app.repositories.repository_repository import RepositoryRepository

log = structlog.get_logger(__name__)


class ASTParseStage(AnalysisStage):
    """Pipeline stage for structural AST/CST parsing."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._registry = get_parser_registry()
        self._normalizer = NormalizationEngine()
        self._storage = LocalSourceStorage()
        self._settings = get_settings()
        self._ast_repo = ASTRepository(session)

    @property
    def name(self) -> str:
        return "ast_parse"

    @property
    def version(self) -> str:
        return "0.2.0"

    @property
    def dependencies(self) -> list[str]:
        return ["persist_results"]

    async def execute(self, context: StageContext) -> StageResult:
        t_start = time.perf_counter()

        # 1. Fetch repository for local_path
        repo_repo = RepositoryRepository(self._session)
        repo = await repo_repo.get_by_id(context.repository_id)
        repo_root = repo.local_path if repo else None

        # 2. Fetch all non-binary FileRecords for this scan
        str_scan_id = str(context.scan_id)
        stmt = select(FileRecord).where(
            FileRecord.scan_id == str_scan_id,
            FileRecord.is_binary == False,
        )
        files = list((await self._session.execute(stmt)).scalars().all())

        log.info(
            "ast_parse_stage_started",
            scan_id=str_scan_id,
            total_candidate_files=len(files),
        )

        processed_count = 0
        failed_count = 0
        unsupported_count = 0

        # Concurrency semaphore
        sem = asyncio.Semaphore(self._settings.MAX_PARSE_WORKERS)

        for fr in files:
            async with sem:
                try:
                    await self._parse_and_persist_file(fr, str_scan_id, repo_root)
                    processed_count += 1
                except Exception as exc:
                    failed_count += 1
                    log.error(
                        "file_ast_parse_stage_failed",
                        file_id=str(fr.id),
                        path=fr.relative_path,
                        error=str(exc),
                        exc_info=True,
                    )

        duration = time.perf_counter() - t_start

        log.info(
            "ast_parse_stage_completed",
            scan_id=str_scan_id,
            processed=processed_count,
            failed=failed_count,
            duration_seconds=round(duration, 2),
        )

        return StageResult(
            stage_name=self.name,
            success=(failed_count == 0),
            processed_count=processed_count,
            failed_count=failed_count,
            duration_seconds=duration,
        )

    async def _parse_and_persist_file(
        self,
        file_record: FileRecord,
        scan_id: str,
        repo_root: str | None,
    ) -> None:
        file_id_str = str(file_record.id)
        lang_name = file_record.language or "Unknown"

        # Lookup parser
        parser = self._registry.get(lang_name) or self._registry.get_by_extension(file_record.extension or "")

        now = datetime.now(timezone.utc)

        if parser is None:
            # Create UNSUPPORTED ParserRun
            run = ParserRun(
                file_id=file_id_str,
                scan_id=scan_id,
                language=lang_name,
                parser_name="none",
                parser_version="0.0.0",
                grammar_version="0.0.0",
                engine_version=self._settings.ENGINE_VERSION,
                status=ParseStatus.UNSUPPORTED.value,
                started_at=now,
                completed_at=now,
            )
            await self._ast_repo.create_parser_run(run)
            await self._session.flush()
            return

        # Read source bytes safely using LocalSourceStorage
        try:
            source_bytes = await asyncio.to_thread(
                self._storage.read, file_record.absolute_path, repo_root
            )
        except Exception as exc:
            run = ParserRun(
                file_id=file_id_str,
                scan_id=scan_id,
                language=lang_name,
                parser_name=parser.parser_name,
                parser_version=parser.parser_version,
                grammar_version=parser.grammar_version,
                engine_version=self._settings.ENGINE_VERSION,
                status=ParseStatus.FAILED.value,
                error_message=f"Failed to read source file: {exc}",
                started_at=now,
                completed_at=now,
            )
            await self._ast_repo.create_parser_run(run)
            await self._session.flush()
            return

        # Parse request
        req = ParseRequest(
            file_id=file_id_str,
            absolute_path=file_record.absolute_path,
            relative_path=file_record.relative_path,
            source_bytes=source_bytes,
            language=parser.language,
            sha256=file_record.sha256,
            max_file_size_bytes=self._settings.AST_MAX_FILE_SIZE_BYTES,
        )

        t_start = datetime.now(timezone.utc)

        # Parse via threadpool (CPU-bound)
        parse_result = await asyncio.to_thread(parser.parse, req)

        run_id = str(uuid.uuid4())

        # Normalize
        norm_result = self._normalizer.normalize(
            parse_result=parse_result,
            parser_run_id=run_id,
            file_id=file_id_str,
            scan_id=scan_id,
            relative_path=file_record.relative_path,
            language=parser.language,
            store_raw_nodes=self._settings.AST_STORE_RAW_NODES,
            max_node_count=self._settings.AST_MAX_NODE_COUNT,
        )

        run = ParserRun(
            id=run_id,
            file_id=file_id_str,
            scan_id=scan_id,
            language=parser.language,
            parser_name=parser.parser_name,
            parser_version=parser.parser_version,
            grammar_version=parser.grammar_version,
            engine_version=self._settings.ENGINE_VERSION,
            status=parse_result.status.value,
            error_message=parse_result.error,
            parse_duration_ms=parse_result.parse_duration_ms,
            normalization_duration_ms=norm_result.normalization_duration_ms,
            ast_node_count=parse_result.node_count,
            named_node_count=parse_result.named_node_count,
            error_node_count=parse_result.error_node_count,
            started_at=t_start,
            completed_at=datetime.now(timezone.utc),
        )
        await self._ast_repo.create_parser_run(run)

        # Convert ASTNodeRecord -> ASTNode ORM
        ast_nodes = [
            ASTNode(
                id=nr.id,
                parser_run_id=nr.parser_run_id,
                file_id=nr.file_id,
                language=nr.language,
                node_type=nr.node_type,
                named=nr.named,
                field_name=nr.field_name,
                parent_id=nr.parent_id,
                sibling_index=nr.sibling_index,
                depth=nr.depth,
                start_byte=nr.start_byte,
                end_byte=nr.end_byte,
                start_line=nr.start_line,
                start_column=nr.start_column,
                end_line=nr.end_line,
                end_column=nr.end_column,
                text_hash=nr.text_hash,
                is_error=nr.is_error,
                is_missing=nr.is_missing,
            )
            for nr in norm_result.ast_nodes
        ]

        # Convert ParserDiagnostic -> ASTDiagnostic ORM
        diagnostics = [
            ASTDiagnostic(
                parser_run_id=run.id,
                file_id=file_id_str,
                severity=diag.severity.value,
                message=diag.message,
                node_type=diag.node_type,
                error_code=diag.error_code,
                start_line=diag.start_line,
                start_column=diag.start_column,
                end_line=diag.end_line,
                end_column=diag.end_column,
                start_byte=diag.start_byte,
                end_byte=diag.end_byte,
                parser=diag.parser or parser.parser_name,
                parser_version=diag.parser_version or parser.parser_version,
            )
            for diag in parse_result.diagnostics
        ]

        # Convert RawEntity -> ProgramEntity ORM
        entities = [
            ProgramEntity(
                parser_run_id=run.id,
                file_id=file_id_str,
                language=parser.language,
                entity_type=re.entity_type,
                name=re.name,
                qualified_name=re.qualified_name,
                start_byte=re.start_byte,
                end_byte=re.end_byte,
                start_line=re.start_line,
                start_column=re.start_column,
                end_line=re.end_line,
                end_column=re.end_column,
                entity_metadata=re.metadata,
            )
            for re in norm_result.entities
        ]

        # ASTMetric ORM
        metric_orm = None
        if norm_result.metric:
            m = norm_result.metric
            metric_orm = ASTMetric(
                parser_run_id=m.parser_run_id,
                file_id=m.file_id,
                scan_id=m.scan_id,
                ast_node_count=m.ast_node_count,
                named_node_count=m.named_node_count,
                error_node_count=m.error_node_count,
                max_depth=m.max_depth,
                function_count=m.function_count,
                class_count=m.class_count,
                import_count=m.import_count,
                export_count=m.export_count,
                variable_count=m.variable_count,
                comment_count=m.comment_count,
                docstring_count=m.docstring_count,
            )

        # Bulk save
        await self._ast_repo.bulk_create_ast_nodes(ast_nodes)
        await self._ast_repo.bulk_create_diagnostics(diagnostics)
        await self._ast_repo.bulk_create_entities(entities)
        if metric_orm:
            await self._ast_repo.create_ast_metric(metric_orm)

        await self._session.flush()
