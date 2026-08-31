"""
Knowledge Graph Builder for Unified Code Knowledge Graph.

Consolidates static analysis outputs from Phase 1 through Phase 6 into canonical
nodes, edges, snapshots, and provenance records.
"""

from __future__ import annotations

import time
import uuid
from typing import Dict, List, Optional, Set

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.uckg.canonical_registry import (
    CanonicalIdentityRegistry,
    generate_canonical_key,
    generate_deterministic_edge_id,
    generate_deterministic_node_id,
)
from app.analysis.uckg.edge_types import KnowledgeGraphEdgeType
from app.analysis.uckg.node_types import KnowledgeGraphNodeType
from app.analysis.uckg.provenance import EdgeProvenance, NodeProvenance
from app.analysis.uckg.validator import KnowledgeGraphValidator
from app.models.ast_node import ASTNode
from app.models.call_edge import CallEdge
from app.models.call_site import CallSite
from app.models.cfg import CFGBlock, CFGBranch, CFGEdge, ControlFlowGraph
from app.models.data_flow import DataDefinitionModel, DataFlowEdgeModel, DataUseModel, DefUseEdgeModel
from app.models.dependency import Dependency
from app.models.file_record import FileRecord
from app.models.knowledge_graph import (
    KnowledgeGraphDiagnostic,
    KnowledgeGraphEdge,
    KnowledgeGraphMetric,
    KnowledgeGraphNode,
    KnowledgeGraphSnapshot,
)
from app.models.module import Module
from app.models.program_entity import EntityType, ProgramEntity
from app.models.repository import Repository
from app.models.scan import Scan
from app.models.symbol import Symbol, SymbolKind
from app.models.symbol_reference import SymbolReference

log = structlog.get_logger(__name__)


class KnowledgeGraphBuilder:
    """Multi-stage builder for assembling the Unified Code Knowledge Graph."""

    def __init__(
        self,
        session: AsyncSession,
        scan_id: uuid.UUID,
        repository_id: Optional[uuid.UUID] = None,
        project_id: Optional[uuid.UUID] = None,
    ) -> None:
        self.session = session
        self.scan_id = str(scan_id)
        self.repository_id = str(repository_id) if repository_id else None
        self.project_id = str(project_id) if project_id else None

        self.registry = CanonicalIdentityRegistry(self.scan_id)
        self.nodes: Dict[str, KnowledgeGraphNode] = {}
        self.edges: Dict[str, KnowledgeGraphEdge] = {}
        self.diagnostics: List[KnowledgeGraphDiagnostic] = []

    async def build(self) -> KnowledgeGraphSnapshot:
        """Execute the 14-stage UCKG build pipeline."""
        start_time = time.perf_counter()
        log.info("uckg_build_started", scan_id=self.scan_id)

        # STAGE 1: Load Phase 1 Repository & File Catalog
        await self._stage1_load_phase1_repository()

        # STAGE 2: Load Phase 2 AST Entities
        await self._stage2_load_phase2_ast_entities()

        # STAGE 3: Load Phase 3 Symbols, References & Dependencies
        await self._stage3_load_phase3_symbols()

        # STAGE 4: Load Phase 4 Call Graph
        await self._stage4_load_phase4_call_graph()

        # STAGE 5: Load Phase 5 CFGs & Control Flow
        await self._stage5_load_phase5_control_flow()

        # STAGE 6: Load Phase 6 Data Flow
        await self._stage6_load_phase6_data_flow()

        # STAGE 11: Validate Graph Consistency
        validator = KnowledgeGraphValidator(self.scan_id, self.nodes, self.edges)
        val_result = validator.validate()
        self.diagnostics.extend(val_result.diagnostics)

        # STAGE 12: Persist Graph in PostgreSQL
        await self._stage12_persist_graph()

        # STAGE 13: Create Snapshot & Metrics
        duration_ms = (time.perf_counter() - start_time) * 1000
        snapshot = await self._stage13_create_snapshot(val_result, duration_ms)

        log.info(
            "uckg_build_completed",
            scan_id=self.scan_id,
            nodes=len(self.nodes),
            edges=len(self.edges),
            duration_ms=round(duration_ms, 2),
        )

        return snapshot

    # ── STAGE 1: Phase 1 Repository & Files ───────────────────────────────────

    async def _stage1_load_phase1_repository(self) -> None:
        # Repository Node
        repo_name = "Repository"
        if self.repository_id:
            repo_obj = await self.session.get(Repository, self.repository_id)
            if repo_obj:
                repo_name = repo_obj.name
                if not self.project_id and repo_obj.project_id:
                    self.project_id = str(repo_obj.project_id)

        repo_key = generate_canonical_key("REPOSITORY", repo_name)
        repo_node_id, _ = self.registry.get_or_create_node_id(repo_key)
        self.nodes[repo_node_id] = KnowledgeGraphNode(
            id=repo_node_id,
            scan_id=self.scan_id,
            project_id=self.project_id,
            repository_id=self.repository_id,
            node_type=KnowledgeGraphNodeType.REPOSITORY.value,
            canonical_key=repo_key,
            display_name=repo_name,
            qualified_name=repo_name,
            phase_origin="PHASE_1",
            semantic_status="RESOLVED",
            node_metadata={"repository_id": self.repository_id},
        )

        # File Records
        stmt = select(FileRecord).where(FileRecord.scan_id == self.scan_id)
        result = await self.session.execute(stmt)
        files = result.scalars().all()

        for f in files:
            file_key = generate_canonical_key("FILE", f.relative_path, f.relative_path)
            file_node_id, _ = self.registry.get_or_create_node_id(file_key, entity_ref=str(f.id))
            file_node = KnowledgeGraphNode(
                id=file_node_id,
                scan_id=self.scan_id,
                project_id=self.project_id,
                repository_id=self.repository_id,
                node_type=KnowledgeGraphNodeType.FILE.value,
                canonical_key=file_key,
                display_name=f.filename,
                qualified_name=f.relative_path,
                language=f.language,
                file_id=str(f.id),
                phase_origin="PHASE_1",
                semantic_status="RESOLVED",
                node_metadata={
                    "size_bytes": f.size_bytes,
                    "line_count": f.line_count,
                    "is_binary": f.is_binary,
                    "is_test": f.is_test,
                    "sha256": f.sha256,
                },
            )
            self.nodes[file_node_id] = file_node

            # Edge: REPOSITORY -> CONTAINS -> FILE
            edge_id = generate_deterministic_edge_id(self.scan_id, repo_node_id, file_node_id, "CONTAINS")
            self.edges[edge_id] = KnowledgeGraphEdge(
                id=edge_id,
                scan_id=self.scan_id,
                source_node_id=repo_node_id,
                target_node_id=file_node_id,
                edge_type=KnowledgeGraphEdgeType.CONTAINS.value,
                phase_origin="PHASE_1",
                resolution_status="EXACT",
                confidence="HIGH",
            )

    # ── STAGE 2: Phase 2 AST Entities ─────────────────────────────────────────

    async def _stage2_load_phase2_ast_entities(self) -> None:
        from app.models.parser_run import ParserRun

        stmt = (
            select(ProgramEntity, FileRecord.relative_path)
            .join(ParserRun, ProgramEntity.parser_run_id == ParserRun.id)
            .outerjoin(FileRecord, ProgramEntity.file_id == FileRecord.id)
            .where(ParserRun.scan_id == self.scan_id)
        )
        result = await self.session.execute(stmt)

        for ent, file_rel_path in result.all():
            node_type = self._map_entity_type(ent.entity_type)
            file_rel = file_rel_path or ""
            canonical_key = generate_canonical_key(
                node_type.value,
                ent.qualified_name or ent.name,
                file_rel,
                ent.start_line,
            )

            node_id, _ = self.registry.get_or_create_node_id(canonical_key, entity_ref=str(ent.id))
            node = KnowledgeGraphNode(
                id=node_id,
                scan_id=self.scan_id,
                project_id=self.project_id,
                repository_id=self.repository_id,
                node_type=node_type.value,
                canonical_key=canonical_key,
                display_name=ent.name,
                qualified_name=ent.qualified_name or ent.name,
                language=ent.language,
                file_id=str(ent.file_id) if ent.file_id else None,
                source_node_id=str(ent.ast_node_id) if ent.ast_node_id else None,
                start_line=ent.start_line,
                start_column=ent.start_column,
                end_line=ent.end_line,
                end_column=ent.end_column,
                phase_origin="PHASE_2",
                semantic_status="RESOLVED",
                node_metadata=ent.entity_metadata or {},
            )
            self.nodes[node_id] = node

            # Connect FILE -> CONTAINS -> AST Node
            if ent.file_id:
                file_node_id = self.registry.get_node_id_by_ref(str(ent.file_id))
                if file_node_id and file_node_id in self.nodes:
                    edge_id = generate_deterministic_edge_id(self.scan_id, file_node_id, node_id, "CONTAINS")
                    self.edges[edge_id] = KnowledgeGraphEdge(
                        id=edge_id,
                        scan_id=self.scan_id,
                        source_node_id=file_node_id,
                        target_node_id=node_id,
                        edge_type=KnowledgeGraphEdgeType.CONTAINS.value,
                        phase_origin="PHASE_2",
                        resolution_status="EXACT",
                        confidence="HIGH",
                        source_file_id=str(ent.file_id),
                        source_line=ent.start_line,
                    )

    def _map_entity_type(self, et: str) -> KnowledgeGraphNodeType:
        et_upper = et.upper()
        if et_upper in ("FUNCTION", "FUNC"):
            return KnowledgeGraphNodeType.FUNCTION
        if et_upper in ("METHOD",):
            return KnowledgeGraphNodeType.METHOD
        if et_upper in ("CLASS",):
            return KnowledgeGraphNodeType.CLASS
        if et_upper in ("INTERFACE",):
            return KnowledgeGraphNodeType.INTERFACE
        if et_upper in ("ENUM",):
            return KnowledgeGraphNodeType.ENUM
        if et_upper in ("STRUCT",):
            return KnowledgeGraphNodeType.STRUCT
        if et_upper in ("VARIABLE", "VAR"):
            return KnowledgeGraphNodeType.VARIABLE
        if et_upper in ("PARAMETER", "PARAM"):
            return KnowledgeGraphNodeType.PARAMETER
        if et_upper in ("IMPORT",):
            return KnowledgeGraphNodeType.IMPORT
        if et_upper in ("EXPORT",):
            return KnowledgeGraphNodeType.EXPORT
        return KnowledgeGraphNodeType.SYMBOL

    # ── STAGE 3: Phase 3 Symbols, References & Dependencies ───────────────────

    async def _stage3_load_phase3_symbols(self) -> None:
        stmt = (
            select(Symbol, FileRecord.relative_path)
            .outerjoin(FileRecord, Symbol.file_id == FileRecord.id)
            .where(Symbol.scan_id == self.scan_id)
        )
        res = await self.session.execute(stmt)

        for sym, file_rel_path in res.all():
            node_type = self._map_symbol_kind(sym.symbol_kind)
            file_rel = file_rel_path or ""
            canonical_key = generate_canonical_key(
                node_type.value,
                sym.qualified_name or sym.name,
                file_rel,
                sym.start_line,
            )

            # Deduplicate with Phase 2 entity node if key matches!
            node_id, is_new = self.registry.get_or_create_node_id(canonical_key, entity_ref=str(sym.id))
            if is_new or node_id not in self.nodes:
                self.nodes[node_id] = KnowledgeGraphNode(
                    id=node_id,
                    scan_id=self.scan_id,
                    project_id=self.project_id,
                    repository_id=self.repository_id,
                    node_type=node_type.value,
                    canonical_key=canonical_key,
                    display_name=sym.name,
                    qualified_name=sym.qualified_name or sym.name,
                    language=sym.language,
                    file_id=str(sym.file_id) if sym.file_id else None,
                    symbol_id=str(sym.id),
                    start_line=sym.start_line,
                    start_column=sym.start_column,
                    end_line=sym.end_line,
                    end_column=sym.end_column,
                    phase_origin="PHASE_3",
                    semantic_status="RESOLVED",
                )
            else:
                # Merge Phase 3 metadata onto existing Phase 2 node
                existing = self.nodes[node_id]
                existing.symbol_id = str(sym.id)
                existing.phase_origin = "PHASE_2+PHASE_3"

        # Symbol References
        stmt_ref = select(SymbolReference).where(SymbolReference.scan_id == self.scan_id)
        ref_res = await self.session.execute(stmt_ref)
        references = ref_res.scalars().all()

        for ref in references:
            if ref.resolved_symbol_id:
                target_node_id = self.registry.get_node_id_by_ref(str(ref.resolved_symbol_id))
                source_file_node_id = self.registry.get_node_id_by_ref(str(ref.file_id)) if ref.file_id else None

                if target_node_id and source_file_node_id and target_node_id in self.nodes:
                    edge_type = KnowledgeGraphEdgeType.REFERENCES.value
                    edge_id = generate_deterministic_edge_id(self.scan_id, source_file_node_id, target_node_id, edge_type)
                    self.edges[edge_id] = KnowledgeGraphEdge(
                        id=edge_id,
                        scan_id=self.scan_id,
                        source_node_id=source_file_node_id,
                        target_node_id=target_node_id,
                        edge_type=edge_type,
                        phase_origin="PHASE_3",
                        resolution_status=ref.resolution_status.upper() if ref.resolution_status else "RESOLVED",
                        confidence="HIGH" if ref.resolution_status == "resolved" else "MEDIUM",
                        source_file_id=str(ref.file_id) if ref.file_id else None,
                        source_line=ref.start_line,
                        source_column=ref.start_column,
                    )

        # Module Dependencies
        stmt_dep = select(Dependency).where(Dependency.scan_id == self.scan_id)
        dep_res = await self.session.execute(stmt_dep)
        deps = dep_res.scalars().all()

        for dep in deps:
            source_node_id = self.registry.get_node_id_by_ref(str(dep.source_module_id)) if dep.source_module_id else None
            target_node_id = self.registry.get_node_id_by_ref(str(dep.target_module_id)) if dep.target_module_id else None

            if not source_node_id and dep.source_module_id:
                # Create Module Node
                mod_key = generate_canonical_key("MODULE", str(dep.source_module_id))
                source_node_id, _ = self.registry.get_or_create_node_id(mod_key, entity_ref=str(dep.source_module_id))
                if source_node_id not in self.nodes:
                    self.nodes[source_node_id] = KnowledgeGraphNode(
                        id=source_node_id,
                        scan_id=self.scan_id,
                        project_id=self.project_id,
                        repository_id=self.repository_id,
                        node_type=KnowledgeGraphNodeType.MODULE.value,
                        canonical_key=mod_key,
                        display_name=str(dep.source_module_id),
                        qualified_name=str(dep.source_module_id),
                        phase_origin="PHASE_3",
                        semantic_status="RESOLVED",
                    )

            if not target_node_id and dep.target_module_id:
                target_key = generate_canonical_key("MODULE", str(dep.target_module_id))
                target_node_id, _ = self.registry.get_or_create_node_id(target_key, entity_ref=str(dep.target_module_id))
                if target_node_id not in self.nodes:
                    self.nodes[target_node_id] = KnowledgeGraphNode(
                        id=target_node_id,
                        scan_id=self.scan_id,
                        project_id=self.project_id,
                        repository_id=self.repository_id,
                        node_type=KnowledgeGraphNodeType.MODULE.value,
                        canonical_key=target_key,
                        display_name=str(dep.target_module_id),
                        qualified_name=str(dep.target_module_id),
                        phase_origin="PHASE_3",
                        semantic_status="RESOLVED",
                    )

            if source_node_id and target_node_id:
                edge_id = generate_deterministic_edge_id(self.scan_id, source_node_id, target_node_id, "DEPENDS_ON")
                self.edges[edge_id] = KnowledgeGraphEdge(
                    id=edge_id,
                    scan_id=self.scan_id,
                    source_node_id=source_node_id,
                    target_node_id=target_node_id,
                    edge_type=KnowledgeGraphEdgeType.DEPENDS_ON.value,
                    phase_origin="PHASE_3",
                    resolution_status="EXACT",
                    confidence="HIGH",
                    edge_metadata={"dependency_type": dep.dependency_type, "imported_symbol": dep.imported_symbol},
                )

    def _map_symbol_kind(self, sk: str) -> KnowledgeGraphNodeType:
        sk_upper = sk.upper()
        if sk_upper in ("FUNCTION", "FUNC"):
            return KnowledgeGraphNodeType.FUNCTION
        if sk_upper in ("METHOD",):
            return KnowledgeGraphNodeType.METHOD
        if sk_upper in ("CLASS",):
            return KnowledgeGraphNodeType.CLASS
        if sk_upper in ("INTERFACE",):
            return KnowledgeGraphNodeType.INTERFACE
        if sk_upper in ("VARIABLE", "VAR"):
            return KnowledgeGraphNodeType.VARIABLE
        if sk_upper in ("PARAMETER", "PARAM"):
            return KnowledgeGraphNodeType.PARAMETER
        return KnowledgeGraphNodeType.SYMBOL

    # ── STAGE 4: Phase 4 Call Graph ───────────────────────────────────────────

    async def _stage4_load_phase4_call_graph(self) -> None:
        stmt = select(CallEdge).where(CallEdge.scan_id == self.scan_id)
        res = await self.session.execute(stmt)
        call_edges = res.scalars().all()

        for edge in call_edges:
            caller_node_id = self.registry.get_node_id_by_ref(str(edge.caller_symbol_id)) if edge.caller_symbol_id else None
            callee_node_id = self.registry.get_node_id_by_ref(str(edge.callee_symbol_id)) if edge.callee_symbol_id else None

            if caller_node_id and callee_node_id and caller_node_id in self.nodes and callee_node_id in self.nodes:
                edge_type = KnowledgeGraphEdgeType.CALLS.value
                if edge.edge_type and edge.edge_type.upper() == "POSSIBLE":
                    edge_type = KnowledgeGraphEdgeType.POSSIBLE_CALL.value

                edge_id = generate_deterministic_edge_id(self.scan_id, caller_node_id, callee_node_id, edge_type)
                self.edges[edge_id] = KnowledgeGraphEdge(
                    id=edge_id,
                    scan_id=self.scan_id,
                    source_node_id=caller_node_id,
                    target_node_id=callee_node_id,
                    edge_type=edge_type,
                    phase_origin="PHASE_4",
                    resolution_status=edge.resolution_status.upper() if edge.resolution_status else "RESOLVED",
                    confidence="HIGH",
                    source_file_id=str(edge.source_file_id) if edge.source_file_id else None,
                    source_line=edge.source_line,
                    edge_metadata={"call_site_id": str(edge.call_site_id) if edge.call_site_id else None},
                )

    # ── STAGE 5: Phase 5 Control Flow Graph ───────────────────────────────────

    async def _stage5_load_phase5_control_flow(self) -> None:
        # CFGs & Basic Blocks
        stmt_cfg = select(ControlFlowGraph).where(ControlFlowGraph.scan_id == self.scan_id)
        cfg_res = await self.session.execute(stmt_cfg)
        cfgs = cfg_res.scalars().all()

        for cfg in cfgs:
            # Connect Function Node -> HAS_CFG -> BasicBlock
            func_node_id = self.registry.get_node_id_by_ref(str(cfg.symbol_id)) if cfg.symbol_id else None

            # CFG Blocks
            stmt_blk = select(CFGBlock).where(CFGBlock.cfg_id == cfg.id)
            blk_res = await self.session.execute(stmt_blk)
            blocks = blk_res.scalars().all()

            for blk in blocks:
                blk_key = generate_canonical_key("BASIC_BLOCK", f"Block-{blk.sequence_number}", str(cfg.id), blk.start_line)
                blk_node_id, _ = self.registry.get_or_create_node_id(blk_key, entity_ref=str(blk.id))
                self.nodes[blk_node_id] = KnowledgeGraphNode(
                    id=blk_node_id,
                    scan_id=self.scan_id,
                    project_id=self.project_id,
                    repository_id=self.repository_id,
                    node_type=KnowledgeGraphNodeType.BASIC_BLOCK.value,
                    canonical_key=blk_key,
                    display_name=f"Block {blk.sequence_number}",
                    qualified_name=f"{cfg.name}::Block-{blk.sequence_number}",
                    start_line=blk.start_line,
                    end_line=blk.end_line,
                    phase_origin="PHASE_5",
                    semantic_status="RESOLVED",
                    node_metadata={"block_type": blk.block_type, "statement_count": blk.statement_count},
                )

                if func_node_id and func_node_id in self.nodes:
                    edge_id = generate_deterministic_edge_id(self.scan_id, func_node_id, blk_node_id, "CONTAINS")
                    self.edges[edge_id] = KnowledgeGraphEdge(
                        id=edge_id,
                        scan_id=self.scan_id,
                        source_node_id=func_node_id,
                        target_node_id=blk_node_id,
                        edge_type=KnowledgeGraphEdgeType.CONTAINS.value,
                        phase_origin="PHASE_5",
                        resolution_status="EXACT",
                        confidence="HIGH",
                    )

            # CFG Edges
            stmt_edge = select(CFGEdge).where(CFGEdge.cfg_id == cfg.id)
            edge_res = await self.session.execute(stmt_edge)
            cfg_edges = edge_res.scalars().all()

            for c_edge in cfg_edges:
                src_blk_id = self.registry.get_node_id_by_ref(str(c_edge.source_block_id))
                tgt_blk_id = self.registry.get_node_id_by_ref(str(c_edge.target_block_id))

                if src_blk_id and tgt_blk_id:
                    edge_type = KnowledgeGraphEdgeType.FLOWS_TO.value
                    if c_edge.edge_type and "BRANCH" in c_edge.edge_type.upper():
                        edge_type = KnowledgeGraphEdgeType.BRANCHES_TO.value
                    elif c_edge.edge_type and "LOOP" in c_edge.edge_type.upper():
                        edge_type = KnowledgeGraphEdgeType.LOOP_BACK.value

                    edge_id = generate_deterministic_edge_id(self.scan_id, src_blk_id, tgt_blk_id, edge_type)
                    self.edges[edge_id] = KnowledgeGraphEdge(
                        id=edge_id,
                        scan_id=self.scan_id,
                        source_node_id=src_blk_id,
                        target_node_id=tgt_blk_id,
                        edge_type=edge_type,
                        phase_origin="PHASE_5",
                        resolution_status="EXACT",
                        confidence="HIGH",
                        condition=c_edge.condition,
                    )

    # ── STAGE 6: Phase 6 Data Flow ────────────────────────────────────────────

    async def _stage6_load_phase6_data_flow(self) -> None:
        # Definitions
        stmt_def = select(DataDefinitionModel).where(DataDefinitionModel.scan_id == self.scan_id)
        def_res = await self.session.execute(stmt_def)
        defs = def_res.scalars().all()

        for d in defs:
            def_key = generate_canonical_key("DEFINITION", d.symbol_name, str(d.cfg_id), d.source_line)
            def_node_id, _ = self.registry.get_or_create_node_id(def_key, entity_ref=str(d.id))
            self.nodes[def_node_id] = KnowledgeGraphNode(
                id=def_node_id,
                scan_id=self.scan_id,
                project_id=self.project_id,
                repository_id=self.repository_id,
                node_type=KnowledgeGraphNodeType.DEFINITION.value,
                canonical_key=def_key,
                display_name=f"def({d.symbol_name})",
                qualified_name=f"def::{d.symbol_name}",
                start_line=d.source_line,
                start_column=d.source_column,
                phase_origin="PHASE_6",
                semantic_status="RESOLVED",
                node_metadata={"definition_type": d.definition_type},
            )

        # Uses
        stmt_use = select(DataUseModel).where(DataUseModel.scan_id == self.scan_id)
        use_res = await self.session.execute(stmt_use)
        uses = use_res.scalars().all()

        for u in uses:
            use_key = generate_canonical_key("USE", u.symbol_name, str(u.cfg_id), u.source_line)
            use_node_id, _ = self.registry.get_or_create_node_id(use_key, entity_ref=str(u.id))
            self.nodes[use_node_id] = KnowledgeGraphNode(
                id=use_node_id,
                scan_id=self.scan_id,
                project_id=self.project_id,
                repository_id=self.repository_id,
                node_type=KnowledgeGraphNodeType.USE.value,
                canonical_key=use_key,
                display_name=f"use({u.symbol_name})",
                qualified_name=f"use::{u.symbol_name}",
                start_line=u.source_line,
                start_column=u.source_column,
                phase_origin="PHASE_6",
                semantic_status="RESOLVED",
                node_metadata={"use_type": u.use_type},
            )

        # Def-Use Chains (DATA_FLOWS_TO)
        stmt_du = select(DefUseEdgeModel).where(DefUseEdgeModel.scan_id == self.scan_id)
        du_res = await self.session.execute(stmt_du)
        du_edges = du_res.scalars().all()

        for du in du_edges:
            src_node_id = self.registry.get_node_id_by_ref(str(du.definition_id))
            tgt_node_id = self.registry.get_node_id_by_ref(str(du.use_id))

            if src_node_id and tgt_node_id:
                edge_id = generate_deterministic_edge_id(self.scan_id, src_node_id, tgt_node_id, "DATA_FLOWS_TO")
                self.edges[edge_id] = KnowledgeGraphEdge(
                    id=edge_id,
                    scan_id=self.scan_id,
                    source_node_id=src_node_id,
                    target_node_id=tgt_node_id,
                    edge_type=KnowledgeGraphEdgeType.DATA_FLOWS_TO.value,
                    phase_origin="PHASE_6",
                    resolution_status="EXACT",
                    confidence="HIGH",
                )

    # ── STAGE 12: Persist Graph to PostgreSQL ────────────────────────────────

    async def _stage12_persist_graph(self) -> None:
        # Save Nodes
        for node in self.nodes.values():
            self.session.add(node)
        await self.session.flush()

        # Save Edges
        for edge in self.edges.values():
            self.session.add(edge)
        await self.session.flush()

        # Save Diagnostics
        for diag in self.diagnostics:
            self.session.add(diag)
        await self.session.flush()

    # ── STAGE 13: Create Snapshot & Metrics ───────────────────────────────────

    async def _stage13_create_snapshot(self, val_result: Any, duration_ms: float) -> KnowledgeGraphSnapshot:
        snapshot = KnowledgeGraphSnapshot(
            id=str(uuid.uuid4()),
            scan_id=self.scan_id,
            project_id=self.project_id,
            repository_id=self.repository_id,
            schema_version="1.0",
            status="COMPLETED",
            node_count=len(self.nodes),
            edge_count=len(self.edges),
            provenance_completeness=val_result.provenance_completeness,
            resolution_rate=val_result.resolution_rate,
            orphan_count=val_result.orphan_count,
            duplicate_count=val_result.duplicate_count,
            analysis_versions={"uckg": "1.0.0", "duration_ms": round(duration_ms, 2)},
        )
        self.session.add(snapshot)

        metrics = KnowledgeGraphMetric(
            id=str(uuid.uuid4()),
            scan_id=self.scan_id,
            metrics_data=val_result.to_dict(),
        )
        self.session.add(metrics)

        await self.session.commit()
        return snapshot
