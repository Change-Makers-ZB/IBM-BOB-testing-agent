"""
Phase 8: Logic Analysis Engine & Finding Deduplicator.

Orchestrates Phase 1-7 data loading into LogicRuleContext, rule execution,
finding deduplication, fingerprint generation, and persistence.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Set
import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.logic.rule import LogicFindingBuilder, LogicRuleContext, LogicRuleRegistry
from app.models.logic_intelligence import (
    FindingSeverity,
    FindingStatus,
    LogicAnalysisMetricsModel,
    LogicFinding,
    LogicRuleModel,
)

log = structlog.get_logger(__name__)


class FindingDeduplicator:
    """Deduplicates findings produced by multiple logic rules operating on overlapping AST/CFG locations."""

    @classmethod
    def deduplicate(cls, findings: List[LogicFindingBuilder]) -> List[LogicFindingBuilder]:
        seen_fingerprints: Set[str] = set()
        unique_findings: List[LogicFindingBuilder] = []

        for f in findings:
            fp = f.generate_fingerprint()
            if fp not in seen_fingerprints:
                seen_fingerprints.add(fp)
                unique_findings.append(f)

        return unique_findings


class LogicAnalysisEngine:
    """Core analysis engine for Phase 8 Logic Intelligence."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def run(self, scan_id: str, repository_id: str, project_id: Optional[str] = None) -> LogicAnalysisMetricsModel:
        """Execute all registered Phase 8 logic rules against scan data."""
        start_time = time.perf_counter()
        log.info("logic_engine_start", scan_id=scan_id)

        # 1. Build LogicRuleContext from database records
        ctx = await self._build_context(scan_id, repository_id, project_id)

        # 2. Run all active rules
        raw_findings: List[LogicFindingBuilder] = []
        rules = LogicRuleRegistry.list_rules()

        for rule in rules:
            if not rule.enabled:
                continue

            r_start = time.perf_counter()
            try:
                result = rule.analyze(ctx)
                duration_ms = (time.perf_counter() - r_start) * 1000
                if result.status == "COMPLETED" and result.findings:
                    raw_findings.extend(result.findings)
                log.debug("rule_executed", rule_id=rule.rule_id, findings=len(result.findings), duration_ms=duration_ms)
            except Exception as exc:
                log.error("rule_execution_failed", rule_id=rule.rule_id, error=str(exc))

        # 3. Deduplicate findings
        unique_findings = FindingDeduplicator.deduplicate(raw_findings)

        # 4. Save findings to DB
        db_findings: List[LogicFinding] = []
        for f in unique_findings:
            fp = f.generate_fingerprint()
            db_finding = LogicFinding(
                scan_id=scan_id,
                project_id=project_id,
                repository_id=repository_id,
                file_id=f.file_id,
                symbol_id=f.symbol_id,
                function_id=f.function_id,
                cfg_id=f.cfg_id,
                block_id=f.block_id,
                rule_id=f.rule_id,
                finding_type=f.finding_type,
                category=f.category,
                severity=f.severity,
                confidence=f.confidence,
                status=f.status,
                title=f.title,
                description=f.description,
                reason=f.reason,
                source_location=f.source_location,
                fingerprint=fp,
                related_nodes=f.related_nodes,
                related_edges=f.related_edges,
                evidence=[e.__dict__ for e in f.evidence] if f.evidence else [],
                conditions=f.conditions,
                path=f.path,
                phase_origins=f.phase_origins or ["PHASE_8"],
                metadata_json=f.metadata,
            )
            db_findings.append(db_finding)

        if db_findings:
            self.session.add_all(db_findings)

        # 5. Compute & Save aggregate metrics
        counts = {
            "total": len(unique_findings),
            "critical": sum(1 for f in unique_findings if f.severity == FindingSeverity.CRITICAL.value),
            "high": sum(1 for f in unique_findings if f.severity == FindingSeverity.HIGH.value),
            "medium": sum(1 for f in unique_findings if f.severity == FindingSeverity.MEDIUM.value),
            "low": sum(1 for f in unique_findings if f.severity == FindingSeverity.LOW.value),
            "info": sum(1 for f in unique_findings if f.severity == FindingSeverity.INFO.value),
            "confirmed": sum(1 for f in unique_findings if f.status == FindingStatus.CONFIRMED.value),
            "probable": sum(1 for f in unique_findings if f.status == FindingStatus.PROBABLE.value),
            "possible": sum(1 for f in unique_findings if f.status == FindingStatus.POSSIBLE.value),
            "heuristic": sum(1 for f in unique_findings if f.status == FindingStatus.HEURISTIC.value),
        }

        metrics = LogicAnalysisMetricsModel(
            scan_id=scan_id,
            total_findings=counts["total"],
            critical_findings=counts["critical"],
            high_findings=counts["high"],
            medium_findings=counts["medium"],
            low_findings=counts["low"],
            info_findings=counts["info"],
            confirmed_findings=counts["confirmed"],
            probable_findings=counts["probable"],
            possible_findings=counts["possible"],
            heuristic_findings=counts["heuristic"],
            metrics_data={
                "execution_time_seconds": round(time.perf_counter() - start_time, 3),
                "rules_executed": len(rules),
                "unique_fingerprints": len(db_findings),
            },
        )
        self.session.add(metrics)
        await self.session.flush()

        log.info("logic_engine_complete", scan_id=scan_id, findings_count=len(db_findings))
        return metrics

    async def _build_context(self, scan_id: str, repository_id: str, project_id: Optional[str]) -> LogicRuleContext:
        """Load static analysis records from Phases 1-7 for context construction."""
        from sqlalchemy import select
        from app.models.file_record import FileRecord
        from app.models.program_entity import ProgramEntity
        from app.models.symbol import Symbol
        from app.models.symbol_reference import SymbolReference
        from app.models.call_site import CallSite
        from app.models.call_edge import CallEdge
        from app.models.cfg import ControlFlowGraph, CFGBlock, CFGEdge
        from app.models.data_flow import DataDefinitionModel, DataUseModel, DefUseEdgeModel
        from app.models.knowledge_graph import KnowledgeGraphNode, KnowledgeGraphEdge

        async def _fetch_all(stmt):
            res = await self.session.scalars(stmt)
            return list(res.all())

        files = await _fetch_all(select(FileRecord).where(FileRecord.scan_id == scan_id))
        entities = (await _fetch_all(select(ProgramEntity).where(ProgramEntity.file_id.in_([f.id for f in files])))) if files else []
        symbols = await _fetch_all(select(Symbol).where(Symbol.scan_id == scan_id))
        references = await _fetch_all(select(SymbolReference).where(SymbolReference.scan_id == scan_id))
        call_sites = await _fetch_all(select(CallSite).where(CallSite.scan_id == scan_id))
        call_edges = await _fetch_all(select(CallEdge).where(CallEdge.scan_id == scan_id))
        cfgs = await _fetch_all(select(ControlFlowGraph).where(ControlFlowGraph.scan_id == scan_id))
        cfg_blocks = await _fetch_all(select(CFGBlock).where(CFGBlock.scan_id == scan_id))
        cfg_edges = await _fetch_all(select(CFGEdge).where(CFGEdge.scan_id == scan_id))
        data_defs = await _fetch_all(select(DataDefinitionModel).where(DataDefinitionModel.scan_id == scan_id))
        data_uses = await _fetch_all(select(DataUseModel).where(DataUseModel.scan_id == scan_id))
        def_use_edges = await _fetch_all(select(DefUseEdgeModel).where(DefUseEdgeModel.scan_id == scan_id))
        kg_nodes = await _fetch_all(select(KnowledgeGraphNode).where(KnowledgeGraphNode.scan_id == scan_id))
        kg_edges = await _fetch_all(select(KnowledgeGraphEdge).where(KnowledgeGraphEdge.scan_id == scan_id))

        return LogicRuleContext(
            scan_id=scan_id,
            repository_id=repository_id,
            project_id=project_id,
            file_records=files,
            ast_entities=entities,
            symbols=symbols,
            references=references,
            call_sites=call_sites,
            call_edges=call_edges,
            cfgs=cfgs,
            cfg_blocks=cfg_blocks,
            cfg_edges=cfg_edges,
            data_defs=data_defs,
            data_uses=data_uses,
            def_use_edges=def_use_edges,
            kg_nodes=kg_nodes,
            kg_edges=kg_edges,
        )
