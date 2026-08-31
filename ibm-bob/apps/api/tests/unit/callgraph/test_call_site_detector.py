"""Unit tests for CallSiteDetector."""

import pytest
from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.callgraph.call_site_detector import CallSiteDetector
from app.models.call_site import CallKind


def test_detect_function_call():
    detector = CallSiteDetector()
    nodes = [
        ASTNodeRecord(
            id="node_fn",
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
            id="node_call",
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
            parent_id="node_fn",
            start_byte=20,
            end_byte=40,
            start_line=2,
            start_column=4,
            end_line=2,
            end_column=24,
        ),
        ASTNodeRecord(
            id="node_ident",
            parser_run_id="pr1",
            file_id="f1",
            language="Python",
            node_type="identifier",
            named=True,
            field_name="function",
            text_hash=None,
            is_error=False,
            is_missing=False,
            depth=2,
            sibling_index=0,
            parent_id="node_call",
            start_byte=20,
            end_byte=35,
            start_line=2,
            start_column=4,
            end_line=2,
            end_column=19,
        ),
    ]

    sites = detector.detect_call_sites(nodes, "Python")
    assert len(sites) == 1
    assert sites[0].caller_name == "node_fn"
    assert sites[0].call_kind == CallKind.FUNCTION_CALL.value
