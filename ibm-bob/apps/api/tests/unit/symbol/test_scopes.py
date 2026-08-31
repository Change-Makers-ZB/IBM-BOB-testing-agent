"""Unit tests for ScopeBuilder and SymbolTable."""

import pytest
from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.symbol.scope_builder import ScopeBuilder
from app.analysis.symbol.symbol_table import SymbolTable


def test_symbol_table_lexical_lookup():
    global_table = SymbolTable("scope_global", "global")
    global_table.define("x", {"id": "sym_x_global", "name": "x", "kind": "variable"})

    func_table = SymbolTable("scope_func", "function", parent=global_table)
    func_table.define("x", {"id": "sym_x_local", "name": "x", "kind": "variable"})

    # Local scope lookup should find local x (shadowing)
    sym, scope = func_table.lookup("x")
    assert sym is not None
    assert sym["id"] == "sym_x_local"
    assert scope.scope_id == "scope_func"

    # Lookup in parent scope should find global x
    sym_glob, scope_glob = global_table.lookup("x")
    assert sym_glob is not None
    assert sym_glob["id"] == "sym_x_global"


def test_scope_builder_generates_global_scope():
    builder = ScopeBuilder()
    scopes = builder.build_file_scopes(scan_id="scan_1", file_id="file_1", ast_nodes=[])

    assert len(scopes) == 1
    assert scopes[0].scope_type == "global"
    assert scopes[0].parent_scope_id is None


def test_scope_builder_nested_function_scope():
    builder = ScopeBuilder()
    nodes = [
        ASTNodeRecord(
            id="node_root",
            parser_run_id="run_1",
            file_id="file_1",
            language="python",
            node_type="module",
            named=True,
            field_name=None,
            parent_id=None,
            sibling_index=0,
            depth=0,
            start_byte=0,
            end_byte=100,
            start_line=0,
            start_column=0,
            end_line=10,
            end_column=0,
            text_hash=None,
            is_error=False,
            is_missing=False,
        ),
        ASTNodeRecord(
            id="node_fn",
            parser_run_id="run_1",
            file_id="file_1",
            language="python",
            node_type="function_definition",
            named=True,
            field_name=None,
            parent_id="node_root",
            sibling_index=0,
            depth=1,
            start_byte=10,
            end_byte=90,
            start_line=1,
            start_column=0,
            end_line=9,
            end_column=0,
            text_hash=None,
            is_error=False,
            is_missing=False,
        ),
    ]

    scopes = builder.build_file_scopes(scan_id="scan_1", file_id="file_1", ast_nodes=nodes)

    assert len(scopes) == 2
    assert scopes[0].scope_type == "global"
    assert scopes[1].scope_type == "function"
    assert scopes[1].parent_scope_id == scopes[0].id
