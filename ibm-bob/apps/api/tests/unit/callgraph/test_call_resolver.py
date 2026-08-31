"""Unit tests for CallResolver."""

import pytest
from app.analysis.callgraph.call_resolver import CallResolver
from app.models.call_site import CallKind, CallResolutionStatus
from app.models.symbol import Symbol, SymbolKind


def test_resolve_local_function():
    resolver = CallResolver()
    sym = Symbol(
        id="sym_1",
        scan_id="s1",
        file_id="f1",
        name="process_data",
        qualified_name="f1:process_data",
        symbol_kind=SymbolKind.FUNCTION.value,
        language="Python",
        visibility="public",
    )

    res = resolver.resolve_call_site(
        callee_name="process_data",
        receiver_name=None,
        call_kind=CallKind.FUNCTION_CALL.value,
        caller_symbol_id="caller_1",
        file_symbols=[sym],
        all_scan_symbols=[sym],
        language="Python",
    )

    assert res.callee_symbol_id == "sym_1"
    assert res.resolution_status == CallResolutionStatus.RESOLVED.value


def test_resolve_stdlib_call():
    resolver = CallResolver()
    res = resolver.resolve_call_site(
        callee_name="os",
        receiver_name=None,
        call_kind=CallKind.FUNCTION_CALL.value,
        caller_symbol_id="caller_1",
        file_symbols=[],
        all_scan_symbols=[],
        language="Python",
    )

    assert res.callee_symbol_id is None
    assert res.resolution_status == CallResolutionStatus.EXTERNAL.value
