"""Unit tests for CFGBuilder in Phase 5 Control Flow Intelligence Engine."""

import pytest
from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.controlflow.cfg_builder import CFGBuilder
from app.models.cfg import BlockType, EdgeType


@pytest.fixture
def builder() -> CFGBuilder:
    return CFGBuilder()


def make_ast_node(
    id: str,
    node_type: str,
    start_line: int,
    end_line: int,
    parent_id: str | None = None,
    language: str = "Python",
) -> ASTNodeRecord:
    return ASTNodeRecord(
        id=id,
        parser_run_id="run_1",
        file_id="file_1",
        language=language,
        node_type=node_type,
        named=True,
        field_name=None,
        parent_id=parent_id,
        sibling_index=0,
        depth=1,
        start_byte=0,
        end_byte=100,
        start_line=start_line,
        start_column=0,
        end_line=end_line,
        end_column=0,
        text_hash=None,
        is_error=False,
        is_missing=False,
    )


def test_cfg_builder_sequential_flow(builder: CFGBuilder) -> None:
    """Test CFG construction for simple sequential statements."""
    unit_node = make_ast_node("unit_1", "function_definition", start_line=1, end_line=5)
    stmt1 = make_ast_node("stmt_1", "expression_statement", start_line=2, end_line=2, parent_id="unit_1")
    stmt2 = make_ast_node("stmt_2", "expression_statement", start_line=3, end_line=3, parent_id="unit_1")

    all_nodes = [unit_node, stmt1, stmt2]
    cfg = builder.build_cfg(
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_1",
        name="test_func",
        unit_node=unit_node,
        all_file_nodes=all_nodes,
        language="Python",
    )

    assert cfg is not None
    assert cfg.entry_block_id in cfg.blocks
    assert cfg.exit_block_id in cfg.blocks
    assert len(cfg.blocks) >= 2
    assert len(cfg.edges) >= 1


def test_cfg_builder_if_else_branching(builder: CFGBuilder) -> None:
    """Test CFG construction for if/else branch decisions."""
    unit_node = make_ast_node("unit_1", "function_definition", start_line=1, end_line=10)
    if_stmt = make_ast_node("if_1", "if_statement", start_line=2, end_line=8, parent_id="unit_1")

    all_nodes = [unit_node, if_stmt]
    cfg = builder.build_cfg(
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_2",
        name="branch_func",
        unit_node=unit_node,
        all_file_nodes=all_nodes,
        language="Python",
    )

    assert len(cfg.branches) == 1
    edge_types = [e.edge_type for e in cfg.edges]
    assert EdgeType.TRUE_BRANCH.value in edge_types
    assert EdgeType.FALSE_BRANCH.value in edge_types


def test_cfg_builder_while_loop(builder: CFGBuilder) -> None:
    """Test CFG construction for while loop structure."""
    unit_node = make_ast_node("unit_1", "function_definition", start_line=1, end_line=10)
    while_stmt = make_ast_node("while_1", "while_statement", start_line=2, end_line=8, parent_id="unit_1")

    all_nodes = [unit_node, while_stmt]
    cfg = builder.build_cfg(
        scan_id="scan_1",
        file_id="file_1",
        symbol_id="sym_3",
        name="loop_func",
        unit_node=unit_node,
        all_file_nodes=all_nodes,
        language="Python",
    )

    edge_types = [e.edge_type for e in cfg.edges]
    assert EdgeType.LOOP_BACK.value in edge_types
    assert EdgeType.LOOP_EXIT.value in edge_types
