"""Unit tests for CallGraphBuilder."""

import pytest
from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.callgraph.call_graph_builder import CallGraphBuilder
from app.models.symbol import Symbol, SymbolKind


def test_build_call_graph():
    builder = CallGraphBuilder()
    sym_caller = Symbol(
        id="sym_caller",
        scan_id="s1",
        file_id="f1",
        name="main",
        qualified_name="main",
        symbol_kind=SymbolKind.FUNCTION.value,
        language="Python",
    )
    sym_callee = Symbol(
        id="sym_callee",
        scan_id="s1",
        file_id="f1",
        name="worker",
        qualified_name="worker",
        symbol_kind=SymbolKind.FUNCTION.value,
        language="Python",
    )

    nodes = [
        ASTNodeRecord(
            id="sym_caller",
            parser_run_id="pr1",
            file_id="f1",
            language="Python",
            node_type="function_definition",
            named=True,
            field_name=None,
            text_hash=None,
            is_error=False,
            is_missing=False,
            depth=0,
            sibling_index=0,
            parent_id=None,
            start_byte=0,
            end_byte=100,
            start_line=1,
            start_column=0,
            end_line=5,
            end_column=0,
        ),
        ASTNodeRecord(
            id="call_node",
            parser_run_id="pr1",
            file_id="f1",
            language="Python",
            node_type="call",
            named=True,
            field_name=None,
            text_hash=None,
            is_error=False,
            is_missing=False,
            depth=1,
            sibling_index=0,
            parent_id="sym_caller",
            start_byte=20,
            end_byte=40,
            start_line=2,
            start_column=4,
            end_line=2,
            end_column=15,
        ),
    ]

    sites, edges, summary = builder.build_graph(
        scan_id="s1",
        symbols=[sym_caller, sym_callee],
        ast_nodes_by_file={"f1": nodes},
        file_languages={"f1": "Python"},
    )

    assert len(sites) == 1
    assert summary.total_call_sites == 1
