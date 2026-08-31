"""CFG Builder Engine constructing deterministic Control Flow Graphs from AST nodes."""

from __future__ import annotations

import structlog
from typing import Any

from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.controlflow.cfg_model import (
    BasicBlock,
    Branch,
    ControlFlowEdge,
    ControlFlowGraph,
    det_block_id,
    det_cfg_id,
    det_edge_id,
)
from app.analysis.controlflow.semantics.base_semantics import ControlFlowSemantics
from app.analysis.controlflow.semantics.javascript_semantics import JavaScriptSemantics
from app.analysis.controlflow.semantics.java_semantics import JavaSemantics
from app.analysis.controlflow.semantics.python_semantics import PythonSemantics
from app.models.cfg import BlockType, BranchType, EdgeType

log = structlog.get_logger(__name__)


class CFGBuilder:
    """Constructs deterministic ControlFlowGraph instances for executable units."""

    def __init__(self) -> None:
        self.python_semantics = PythonSemantics()
        self.js_semantics = JavaScriptSemantics()
        self.java_semantics = JavaSemantics()

    def get_semantics(self, language: str) -> ControlFlowSemantics:
        lang_lower = (language or "").lower()
        if "py" in lang_lower:
            return self.python_semantics
        elif "js" in lang_lower or "ts" in lang_lower or "script" in lang_lower:
            return self.js_semantics
        return self.java_semantics

    def build_cfg(
        self,
        *,
        scan_id: str,
        file_id: str,
        symbol_id: str | None,
        name: str,
        unit_node: ASTNodeRecord,
        all_file_nodes: list[ASTNodeRecord],
        language: str = "Python",
    ) -> ControlFlowGraph:
        """Construct a deterministic CFG for an executable AST unit."""
        semantics = self.get_semantics(language)
        cfg_id = det_cfg_id(scan_id, file_id, symbol_id, name)

        # 1. Collect child nodes inside this unit's scope
        node_map = {n.id: n for n in all_file_nodes}
        unit_children: list[ASTNodeRecord] = []
        
        # BFS traversal within executable unit boundary
        queue = [unit_node.id]
        visited = set(queue)
        while queue:
            curr_id = queue.pop(0)
            curr_node = node_map.get(curr_id)
            if not curr_node:
                continue
            unit_children.append(curr_node)
            # Find direct children
            children = [n for n in all_file_nodes if n.parent_id == curr_id]
            for child in children:
                # Do not descend into nested function/method/class declarations
                if child.node_type not in (
                    "function_definition",
                    "method_declaration",
                    "function_declaration",
                    "class_definition",
                    "class_declaration",
                ) or child.id == unit_node.id:
                    if child.id not in visited:
                        visited.add(child.id)
                        queue.append(child.id)

        # 2. Create ENTRY and EXIT blocks
        entry_block_id = det_block_id(cfg_id, 0, BlockType.ENTRY.value)
        entry_block = BasicBlock(
            block_id=entry_block_id,
            cfg_id=cfg_id,
            sequence_number=0,
            block_type=BlockType.ENTRY.value,
            is_entry=True,
            start_line=unit_node.start_line,
            start_column=unit_node.start_column,
            end_line=unit_node.start_line,
            end_column=unit_node.start_column,
        )

        exit_block_id = det_block_id(cfg_id, 999999, BlockType.EXIT.value)
        exit_block = BasicBlock(
            block_id=exit_block_id,
            cfg_id=cfg_id,
            sequence_number=999999,
            block_type=BlockType.EXIT.value,
            is_exit=True,
            start_line=unit_node.end_line,
            start_column=unit_node.end_column,
            end_line=unit_node.end_line,
            end_column=unit_node.end_column,
        )

        cfg = ControlFlowGraph(
            cfg_id=cfg_id,
            scan_id=scan_id,
            file_id=file_id,
            symbol_id=symbol_id,
            name=name,
            entry_block_id=entry_block_id,
            exit_block_id=exit_block_id,
        )
        cfg.blocks[entry_block_id] = entry_block
        cfg.blocks[exit_block_id] = exit_block

        # 3. Create blocks and edges for executable statements
        seq_num = 1
        curr_block_id = entry_block_id

        # Loop stack for break/continue targets: tuple(loop_header_id, loop_exit_id)
        loop_stack: list[tuple[str, str]] = []

        statements = [n for n in unit_children if n.id != unit_node.id]

        for stmt in statements:
            # Handle Return
            if semantics.is_return_node(stmt):
                ret_block_id = det_block_id(cfg_id, seq_num, BlockType.RETURN.value)
                ret_block = BasicBlock(
                    block_id=ret_block_id,
                    cfg_id=cfg_id,
                    sequence_number=seq_num,
                    block_type=BlockType.RETURN.value,
                )
                ret_block.add_node(stmt.id, stmt.start_line, stmt.start_column, stmt.end_line, stmt.end_column)
                cfg.blocks[ret_block_id] = ret_block
                seq_num += 1

                # Edge from previous to return
                if curr_block_id and curr_block_id in cfg.blocks:
                    e_id = det_edge_id(cfg_id, curr_block_id, ret_block_id, EdgeType.SEQUENTIAL.value)
                    cfg.edges.append(
                        ControlFlowEdge(
                            edge_id=e_id,
                            cfg_id=cfg_id,
                            source_block_id=curr_block_id,
                            target_block_id=ret_block_id,
                            edge_type=EdgeType.SEQUENTIAL.value,
                            source_location=stmt.start_line,
                        )
                    )

                # Edge from return to EXIT
                e_exit_id = det_edge_id(cfg_id, ret_block_id, exit_block_id, EdgeType.RETURN.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_exit_id,
                        cfg_id=cfg_id,
                        source_block_id=ret_block_id,
                        target_block_id=exit_block_id,
                        edge_type=EdgeType.RETURN.value,
                        source_location=stmt.start_line,
                    )
                )
                curr_block_id = None  # Subsequent statements are unreachable unless targeted

            # Handle Throw/Raise
            elif semantics.is_throw_node(stmt):
                throw_block_id = det_block_id(cfg_id, seq_num, BlockType.THROW.value)
                throw_block = BasicBlock(
                    block_id=throw_block_id,
                    cfg_id=cfg_id,
                    sequence_number=seq_num,
                    block_type=BlockType.THROW.value,
                )
                throw_block.add_node(stmt.id, stmt.start_line, stmt.start_column, stmt.end_line, stmt.end_column)
                cfg.blocks[throw_block_id] = throw_block
                seq_num += 1

                if curr_block_id and curr_block_id in cfg.blocks:
                    e_id = det_edge_id(cfg_id, curr_block_id, throw_block_id, EdgeType.SEQUENTIAL.value)
                    cfg.edges.append(
                        ControlFlowEdge(
                            edge_id=e_id,
                            cfg_id=cfg_id,
                            source_block_id=curr_block_id,
                            target_block_id=throw_block_id,
                            edge_type=EdgeType.SEQUENTIAL.value,
                            source_location=stmt.start_line,
                        )
                    )

                e_exit_id = det_edge_id(cfg_id, throw_block_id, exit_block_id, EdgeType.THROW.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_exit_id,
                        cfg_id=cfg_id,
                        source_block_id=throw_block_id,
                        target_block_id=exit_block_id,
                        edge_type=EdgeType.THROW.value,
                        source_location=stmt.start_line,
                    )
                )
                curr_block_id = None

            # Handle Branching (if, switch)
            elif semantics.is_branch_node(stmt):
                cond_block_id = det_block_id(cfg_id, seq_num, BlockType.CONDITION.value)
                cond_block = BasicBlock(
                    block_id=cond_block_id,
                    cfg_id=cfg_id,
                    sequence_number=seq_num,
                    block_type=BlockType.CONDITION.value,
                )
                cond_block.add_node(stmt.id, stmt.start_line, stmt.start_column, stmt.end_line, stmt.end_column)
                cfg.blocks[cond_block_id] = cond_block
                seq_num += 1

                if curr_block_id and curr_block_id in cfg.blocks:
                    e_id = det_edge_id(cfg_id, curr_block_id, cond_block_id, EdgeType.SEQUENTIAL.value)
                    cfg.edges.append(
                        ControlFlowEdge(
                            edge_id=e_id,
                            cfg_id=cfg_id,
                            source_block_id=curr_block_id,
                            target_block_id=cond_block_id,
                            edge_type=EdgeType.SEQUENTIAL.value,
                            source_location=stmt.start_line,
                        )
                    )

                # True Branch Block
                true_block_id = det_block_id(cfg_id, seq_num, BlockType.NORMAL.value)
                true_block = BasicBlock(block_id=true_block_id, cfg_id=cfg_id, sequence_number=seq_num)
                cfg.blocks[true_block_id] = true_block
                seq_num += 1

                # False Branch Block
                false_block_id = det_block_id(cfg_id, seq_num, BlockType.NORMAL.value)
                false_block = BasicBlock(block_id=false_block_id, cfg_id=cfg_id, sequence_number=seq_num)
                cfg.blocks[false_block_id] = false_block
                seq_num += 1

                # Join Block
                join_block_id = det_block_id(cfg_id, seq_num, BlockType.NORMAL.value)
                join_block = BasicBlock(block_id=join_block_id, cfg_id=cfg_id, sequence_number=seq_num)
                cfg.blocks[join_block_id] = join_block
                seq_num += 1

                # Edges from Condition to True / False
                e_true = det_edge_id(cfg_id, cond_block_id, true_block_id, EdgeType.TRUE_BRANCH.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_true,
                        cfg_id=cfg_id,
                        source_block_id=cond_block_id,
                        target_block_id=true_block_id,
                        edge_type=EdgeType.TRUE_BRANCH.value,
                        condition="True",
                        condition_node_id=stmt.id,
                        source_location=stmt.start_line,
                    )
                )

                e_false = det_edge_id(cfg_id, cond_block_id, false_block_id, EdgeType.FALSE_BRANCH.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_false,
                        cfg_id=cfg_id,
                        source_block_id=cond_block_id,
                        target_block_id=false_block_id,
                        edge_type=EdgeType.FALSE_BRANCH.value,
                        condition="False",
                        condition_node_id=stmt.id,
                        source_location=stmt.start_line,
                    )
                )

                # Edges from True / False to Join
                e_t_join = det_edge_id(cfg_id, true_block_id, join_block_id, EdgeType.SEQUENTIAL.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_t_join, cfg_id=cfg_id, source_block_id=true_block_id, target_block_id=join_block_id
                    )
                )

                e_f_join = det_edge_id(cfg_id, false_block_id, join_block_id, EdgeType.SEQUENTIAL.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_f_join, cfg_id=cfg_id, source_block_id=false_block_id, target_block_id=join_block_id
                    )
                )

                # Record Branch
                br_id = f"branch_{stmt.id[:8]}"
                cfg.branches.append(
                    Branch(
                        branch_id=br_id,
                        cfg_id=cfg_id,
                        condition_node_id=stmt.id,
                        source_location=stmt.start_line,
                        true_target=true_block_id,
                        false_target=false_block_id,
                        branch_type=BranchType.IF.value,
                    )
                )

                curr_block_id = join_block_id

            # Handle Loops (while, for)
            elif semantics.is_loop_node(stmt):
                loop_hdr_id = det_block_id(cfg_id, seq_num, BlockType.LOOP_HEADER.value)
                loop_hdr = BasicBlock(
                    block_id=loop_hdr_id,
                    cfg_id=cfg_id,
                    sequence_number=seq_num,
                    block_type=BlockType.LOOP_HEADER.value,
                )
                loop_hdr.add_node(stmt.id, stmt.start_line, stmt.start_column, stmt.end_line, stmt.end_column)
                cfg.blocks[loop_hdr_id] = loop_hdr
                seq_num += 1

                loop_body_id = det_block_id(cfg_id, seq_num, BlockType.LOOP_BODY.value)
                loop_body = BasicBlock(
                    block_id=loop_body_id,
                    cfg_id=cfg_id,
                    sequence_number=seq_num,
                    block_type=BlockType.LOOP_BODY.value,
                )
                cfg.blocks[loop_body_id] = loop_body
                seq_num += 1

                loop_exit_id = det_block_id(cfg_id, seq_num, BlockType.LOOP_EXIT.value)
                loop_exit = BasicBlock(
                    block_id=loop_exit_id,
                    cfg_id=cfg_id,
                    sequence_number=seq_num,
                    block_type=BlockType.LOOP_EXIT.value,
                )
                cfg.blocks[loop_exit_id] = loop_exit
                seq_num += 1

                if curr_block_id and curr_block_id in cfg.blocks:
                    e_id = det_edge_id(cfg_id, curr_block_id, loop_hdr_id, EdgeType.SEQUENTIAL.value)
                    cfg.edges.append(
                        ControlFlowEdge(
                            edge_id=e_id, cfg_id=cfg_id, source_block_id=curr_block_id, target_block_id=loop_hdr_id
                        )
                    )

                # Header to Body (TRUE)
                e_body = det_edge_id(cfg_id, loop_hdr_id, loop_body_id, EdgeType.TRUE_BRANCH.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_body,
                        cfg_id=cfg_id,
                        source_block_id=loop_hdr_id,
                        target_block_id=loop_body_id,
                        edge_type=EdgeType.TRUE_BRANCH.value,
                    )
                )

                # Body to Header (LOOP_BACK)
                e_back = det_edge_id(cfg_id, loop_body_id, loop_hdr_id, EdgeType.LOOP_BACK.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_back,
                        cfg_id=cfg_id,
                        source_block_id=loop_body_id,
                        target_block_id=loop_hdr_id,
                        edge_type=EdgeType.LOOP_BACK.value,
                    )
                )

                # Header to Exit (FALSE)
                e_exit = det_edge_id(cfg_id, loop_hdr_id, loop_exit_id, EdgeType.LOOP_EXIT.value)
                cfg.edges.append(
                    ControlFlowEdge(
                        edge_id=e_exit,
                        cfg_id=cfg_id,
                        source_block_id=loop_hdr_id,
                        target_block_id=loop_exit_id,
                        edge_type=EdgeType.LOOP_EXIT.value,
                    )
                )

                curr_block_id = loop_exit_id

            # Normal Statements
            else:
                if not curr_block_id or curr_block_id not in cfg.blocks:
                    curr_block_id = det_block_id(cfg_id, seq_num, BlockType.NORMAL.value)
                    new_block = BasicBlock(block_id=curr_block_id, cfg_id=cfg_id, sequence_number=seq_num)
                    cfg.blocks[curr_block_id] = new_block
                    seq_num += 1

                curr_block = cfg.blocks[curr_block_id]
                curr_block.add_node(stmt.id, stmt.start_line, stmt.start_column, stmt.end_line, stmt.end_column)

        # Final edge from last active block to EXIT if needed
        if curr_block_id and curr_block_id in cfg.blocks and curr_block_id != exit_block_id:
            e_final = det_edge_id(cfg_id, curr_block_id, exit_block_id, EdgeType.SEQUENTIAL.value)
            cfg.edges.append(
                ControlFlowEdge(
                    edge_id=e_final,
                    cfg_id=cfg_id,
                    source_block_id=curr_block_id,
                    target_block_id=exit_block_id,
                    edge_type=EdgeType.SEQUENTIAL.value,
                )
            )

        # Detect unreachable blocks
        reachable_ids = self._find_reachable_blocks(cfg.entry_block_id, cfg.edges)
        for b_id, b in cfg.blocks.items():
            if b_id not in reachable_ids and not b.is_entry:
                b.block_type = BlockType.UNREACHABLE.value
                cfg.metrics.has_unreachable_blocks = True

        return cfg

    def _find_reachable_blocks(self, entry_id: str, edges: list[ControlFlowEdge]) -> set[str]:
        adj: dict[str, list[str]] = {}
        for e in edges:
            adj.setdefault(e.source_block_id, []).append(e.target_block_id)

        visited = {entry_id}
        queue = [entry_id]
        while queue:
            curr = queue.pop(0)
            for nxt in adj.get(curr, []):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return visited
