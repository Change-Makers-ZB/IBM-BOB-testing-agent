"""Performance benchmark for Phase 4 Call Graph Intelligence Engine."""

import time
import pytest
from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.callgraph.call_graph_builder import CallGraphBuilder
from app.models.symbol import Symbol, SymbolKind


def test_call_graph_resolution_throughput():
    builder = CallGraphBuilder()
    count = 2000

    symbols = [
        Symbol(
            id=f"sym_{i}",
            scan_id="bench_scan",
            file_id="bench_file",
            name=f"func_{i}",
            qualified_name=f"bench_file:func_{i}",
            symbol_kind=SymbolKind.FUNCTION.value,
            language="Python",
        )
        for i in range(1000)
    ]

    nodes = [
        ASTNodeRecord(
            id="parent_fn",
            parser_run_id="pr1",
            file_id="bench_file",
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
        )
    ]

    for i in range(count):
        call_id = f"call_{i}"
        callee_sym_name = f"func_{i % 1000}"
        nodes.append(
            ASTNodeRecord(
                id=call_id,
                parser_run_id="pr1",
                file_id="bench_file",
                language="Python",
                node_type="call",
                named=True,
                field_name=None,
                text_hash=None,
                is_error=False,
                is_missing=False,
                depth=1,
                sibling_index=i,
                parent_id="parent_fn",
                start_byte=i * 10,
                end_byte=(i + 1) * 10,
                start_line=i + 1,
                start_column=0,
                end_line=i + 1,
                end_column=10,
            )
        )
        nodes.append(
            ASTNodeRecord(
                id=f"ident_{i}",
                parser_run_id="pr1",
                file_id="bench_file",
                language="Python",
                node_type=callee_sym_name,
                named=True,
                field_name="function",
                text_hash=None,
                is_error=False,
                is_missing=False,
                depth=2,
                sibling_index=0,
                parent_id=call_id,
                start_byte=i * 10,
                end_byte=(i + 1) * 10,
                start_line=i + 1,
                start_column=0,
                end_line=i + 1,
                end_column=10,
            )
        )

    t0 = time.perf_counter()
    sites, edges, summary = builder.build_graph(
        scan_id="bench_scan",
        symbols=symbols,
        ast_nodes_by_file={"bench_file": nodes},
        file_languages={"bench_file": "Python"},
    )
    elapsed = time.perf_counter() - t0

    throughput = count / max(elapsed, 0.001)
    print(f"\nPhase 4 Call Graph Benchmark: Processed {count} call sites in {elapsed:.3f}s ({throughput:.1f} sites/sec)")

    assert len(sites) == count
    assert elapsed < 5.0
