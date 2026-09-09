"""DataFlowAnalysisStage — Phase 6 pipeline stage executing Data Flow static analysis."""

from __future__ import annotations

import uuid

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.controlflow.cfg_model import (
    BasicBlock as InMemBlock,
)
from app.analysis.controlflow.cfg_model import (
    ControlFlowEdge as InMemEdge,
)
from app.analysis.controlflow.cfg_model import (
    ControlFlowGraph as InMemCFG,
)
from app.analysis.dataflow.def_use_extractor import DefUseExtractor
from app.analysis.dataflow.interprocedural import InterproceduralAnalyzer
from app.analysis.dataflow.live_variables import LiveVariablesAnalyzer
from app.analysis.dataflow.metrics import DataFlowMetricsCalculator
from app.analysis.dataflow.reaching_definitions import ReachingDefinitionsAnalyzer
from app.models.data_flow import (
    DataDefinitionModel,
    DataFlowEdgeModel,
    DataFlowFactModel,
    DataFlowMetricModel,
    DataFlowSummaryModel,
    DataUseModel,
    DefUseEdgeModel,
    VariableLifetimeModel,
)
from app.repositories.cfg_repository import CFGRepository
from app.repositories.data_flow_repository import DataFlowRepository

log = structlog.get_logger(__name__)


class DataFlowAnalysisStage:
    """Executes Phase 6 static data-flow analysis stage for a scan."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._cfg_repo = CFGRepository(session)
        self._data_flow_repo = DataFlowRepository(session)

    async def execute(self, scan_id: uuid.UUID | str) -> None:
        """Run Phase 6 Data Flow analysis pipeline."""
        str_scan_id = str(scan_id)
        log.info("data_flow_stage_started", scan_id=str_scan_id)

        # 1. Fetch CFG records for the scan
        db_cfgs, total = await self._cfg_repo.list_cfgs_by_scan(str_scan_id, limit=500, offset=0)
        if not db_cfgs:
            log.info("data_flow_stage_no_cfgs", scan_id=str_scan_id)
            return

        in_mem_cfgs: list[InMemCFG] = []
        for db_cfg in db_cfgs:
            db_blocks = await self._cfg_repo.get_cfg_blocks(db_cfg.id)
            db_edges = await self._cfg_repo.get_cfg_edges(db_cfg.id)

            in_mem_cfg = InMemCFG(
                cfg_id=db_cfg.id,
                scan_id=db_cfg.scan_id,
                file_id=db_cfg.file_id,
                symbol_id=db_cfg.symbol_id,
                name=db_cfg.name,
                entry_block_id=db_cfg.entry_block_id or "",
                exit_block_id=db_cfg.exit_block_id or "",
            )
            for b in db_blocks:
                in_mem_cfg.blocks[b.id] = InMemBlock(
                    block_id=b.id,
                    cfg_id=b.cfg_id,
                    sequence_number=b.sequence_number,
                    start_line=b.start_line,
                    start_column=b.start_column,
                    block_type=b.block_type,
                    node_ids=b.node_ids or [],
                )
            for e in db_edges:
                in_mem_cfg.edges.append(
                    InMemEdge(
                        edge_id=e.id,
                        cfg_id=e.cfg_id,
                        source_block_id=e.source_block_id,
                        target_block_id=e.target_block_id,
                        edge_type=e.edge_type,
                    )
                )

            in_mem_cfgs.append(in_mem_cfg)

        # 2. Extract definitions and uses
        extractor = DefUseExtractor()
        all_defs = []
        all_uses = []

        for cfg in in_mem_cfgs:
            defs, uses = extractor.extract_def_use(cfg)
            all_defs.extend(defs)
            all_uses.extend(uses)

        # 3. Perform Reaching Definitions analysis
        reaching_analyzer = ReachingDefinitionsAnalyzer()
        all_def_use_chains = []
        all_in_reaching = {}

        for cfg in in_mem_cfgs:
            cfg_defs = [d for d in all_defs if d.cfg_id == cfg.cfg_id]
            cfg_uses = [u for u in all_uses if u.cfg_id == cfg.cfg_id]
            in_reach, out_reach, chains = reaching_analyzer.analyze(cfg, cfg_defs, cfg_uses)
            all_def_use_chains.extend(chains)
            all_in_reaching.update(in_reach)

        # 4. Perform Live Variables analysis
        live_analyzer = LiveVariablesAnalyzer()
        all_lifetimes = []

        for cfg in in_mem_cfgs:
            cfg_defs = [d for d in all_defs if d.cfg_id == cfg.cfg_id]
            cfg_uses = [u for u in all_uses if u.cfg_id == cfg.cfg_id]
            l_in, l_out, lifetimes = live_analyzer.analyze(cfg, cfg_defs, cfg_uses)
            all_lifetimes.extend(lifetimes)

        # 5. Perform Interprocedural analysis
        interproc_analyzer = InterproceduralAnalyzer()
        flow_edges, closure_captures, summaries = interproc_analyzer.analyze_interprocedural_flow(
            str_scan_id, in_mem_cfgs, all_defs, all_uses
        )

        # 6. Calculate Metrics & Diagnostics
        metrics_calc = DataFlowMetricsCalculator()
        diagnostics, metrics_summary = metrics_calc.compute_diagnostics_and_metrics(
            str_scan_id, in_mem_cfgs, all_defs, all_uses, all_def_use_chains, flow_edges, all_lifetimes, all_in_reaching
        )

        def_map = {d.definition_id: d for d in all_defs}
        use_map = {u.use_id: u for u in all_uses}
        facts = []

        for diag in diagnostics:
            if diag.issue_type == "POSSIBLE_UNINITIALIZED_USE":
                for u in all_uses:
                    if u.symbol_id == diag.symbol_id and u.block_id == diag.block_id and u.source_line == diag.source_line:
                        u.metadata_json["is_uninitialized"] = True
                        facts.append(
                            DataFlowFactModel(
                                scan_id=str_scan_id,
                                cfg_id=u.cfg_id,
                                analysis_type="UNINITIALIZED_USE",
                                symbol_id=u.symbol_id,
                                block_id=u.block_id,
                                use_id=u.use_id,
                                state="UNINITIALIZED",
                                source_location=f"line:{u.source_line}",
                                metadata_json={"message": diag.message},
                            )
                        )
            elif diag.issue_type in ("DEAD_DEFINITION", "DEAD_STORE"):
                for d in all_defs:
                    if d.symbol_id == diag.symbol_id and d.block_id == diag.block_id and d.source_line == diag.source_line:
                        d.metadata_json[f"is_{diag.issue_type.lower()}"] = True
                        facts.append(
                            DataFlowFactModel(
                                scan_id=str_scan_id,
                                cfg_id=d.cfg_id,
                                analysis_type=diag.issue_type,
                                symbol_id=d.symbol_id,
                                block_id=d.block_id,
                                definition_id=d.definition_id,
                                state="DEAD",
                                source_location=f"line:{d.source_line}",
                                metadata_json={"message": diag.message},
                            )
                        )

        # 7. Persist to Database
        db_defs = [
            DataDefinitionModel(
                id=d.definition_id,
                scan_id=d.scan_id,
                cfg_id=d.cfg_id,
                block_id=d.block_id,
                symbol_id=d.symbol_id,
                symbol_name=d.symbol_name,
                source_node_id=d.source_node_id,
                definition_type=d.definition_type,
                source_line=d.source_line,
                source_column=d.source_column,
                expression_node_id=d.expression_node_id,
                metadata_json=d.metadata_json,
            )
            for d in all_defs
        ]
        await self._data_flow_repo.bulk_create_definitions(db_defs)

        db_uses = [
            DataUseModel(
                id=u.use_id,
                scan_id=u.scan_id,
                cfg_id=u.cfg_id,
                block_id=u.block_id,
                symbol_id=u.symbol_id,
                symbol_name=u.symbol_name,
                source_node_id=u.source_node_id,
                use_type=u.use_type,
                source_line=u.source_line,
                source_column=u.source_column,
                expression_node_id=u.expression_node_id,
                metadata_json=u.metadata_json,
            )
            for u in all_uses
        ]
        await self._data_flow_repo.bulk_create_uses(db_uses)

        db_chains = [
            DefUseEdgeModel(
                id=c.chain_id,
                scan_id=c.scan_id,
                definition_id=c.definition_id,
                use_id=c.use_id,
                symbol_id=c.symbol_id,
                cfg_id=c.cfg_id,
                block_id=c.block_id,
                metadata_json=c.metadata_json,
            )
            for c in all_def_use_chains
        ]
        await self._data_flow_repo.bulk_create_def_use_edges(db_chains)

        db_edges = [
            DataFlowEdgeModel(
                id=e.edge_id,
                scan_id=e.scan_id,
                source_entity_id=e.source_entity_id,
                target_entity_id=e.target_entity_id,
                edge_type=e.edge_type,
                source_symbol_id=e.source_symbol_id,
                target_symbol_id=e.target_symbol_id,
                source_node_id=e.source_node_id,
                target_node_id=e.target_node_id,
                source_line=e.source_line,
                target_line=e.target_line,
                confidence=e.confidence,
                status=e.status,
                condition=e.condition,
                metadata_json=e.metadata_json,
            )
            for e in flow_edges
        ]
        await self._data_flow_repo.bulk_create_data_flow_edges(db_edges)

        db_summaries = [
            DataFlowSummaryModel(
                scan_id=s.scan_id,
                symbol_id=s.symbol_id,
                function_name=s.function_name,
                parameters={"items": s.parameters},
                return_dependencies={"items": s.return_dependencies},
                global_reads={"items": s.global_reads},
                global_writes={"items": s.global_writes},
                field_reads={"items": s.field_reads},
                field_writes={"items": s.field_writes},
                may_throw=s.may_throw,
                data_flow_edges_count=s.data_flow_edges_count,
            )
            for s in summaries
        ]
        await self._data_flow_repo.bulk_create_summaries(db_summaries)

        db_lifetimes = [
            VariableLifetimeModel(
                scan_id=lt.scan_id,
                cfg_id=lt.cfg_id,
                symbol_id=lt.symbol_id,
                symbol_name=lt.symbol_name,
                start_block_id=lt.start_block_id,
                end_block_id=lt.end_block_id,
                first_definition_line=lt.first_definition_line,
                last_use_line=lt.last_use_line,
                live_blocks={"items": lt.live_blocks},
                is_live_at_exit=lt.is_live_at_exit,
            )
            for lt in all_lifetimes
        ]
        await self._data_flow_repo.bulk_create_lifetimes(db_lifetimes)

        if facts:
            await self._data_flow_repo.bulk_create_facts(facts)

        db_metrics = DataFlowMetricModel(
            scan_id=str_scan_id,
            total_definitions=metrics_summary.total_definitions,
            total_uses=metrics_summary.total_uses,
            total_def_use_edges=metrics_summary.total_def_use_edges,
            total_use_def_edges=metrics_summary.total_use_def_edges,
            reaching_definition_count=metrics_summary.reaching_definition_count,
            live_variable_count=metrics_summary.live_variable_count,
            dead_definition_count=metrics_summary.dead_definition_count,
            dead_store_count=metrics_summary.dead_store_count,
            uninitialized_use_count=metrics_summary.uninitialized_use_count,
            parameter_flow_count=metrics_summary.parameter_flow_count,
            return_flow_count=metrics_summary.return_flow_count,
            field_flow_count=metrics_summary.field_flow_count,
            closure_flow_count=metrics_summary.closure_flow_count,
            data_flow_complexity_index=metrics_summary.data_flow_complexity_index,
        )
        await self._data_flow_repo.save_metrics(db_metrics)

        await self._session.commit()
        log.info(
            "data_flow_stage_completed",
            scan_id=str_scan_id,
            total_defs=len(all_defs),
            total_uses=len(all_uses),
            total_edges=len(flow_edges),
        )
