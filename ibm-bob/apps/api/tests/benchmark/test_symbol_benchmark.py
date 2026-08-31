"""10,000+ Symbol Performance Benchmark Suite for Phase 3."""

import time
import pytest
from app.analysis.ast.normalization.entity_extractor import RawEntity
from app.analysis.symbol.resolution_engine import SymbolResolutionEngine


def test_10k_symbol_resolution_benchmark():
    engine = SymbolResolutionEngine()

    files_payload = []
    num_files = 100
    entities_per_file = 100  # Total = 10,000 symbols

    for f_idx in range(num_files):
        f_id = f"file_{f_idx}"
        rel_path = f"modules/mod_{f_idx}.py"
        entities = []

        for e_idx in range(entities_per_file):
            e_name = f"symbol_{f_idx}_{e_idx}"
            qname = f"modules.mod_{f_idx}.{e_name}"
            entities.append(
                RawEntity(
                    entity_type="function" if e_idx % 2 == 0 else "class",
                    name=e_name,
                    qualified_name=qname,
                    start_byte=e_idx * 50,
                    end_byte=(e_idx + 1) * 50,
                    start_line=e_idx * 5,
                    start_column=0,
                    end_line=e_idx * 5 + 4,
                    end_column=0,
                )
            )

        # Add an import in each file pointing to previous file's symbol
        if f_idx > 0:
            target_sym = f"symbol_{f_idx - 1}_0"
            entities.append(
                RawEntity(
                    entity_type="import",
                    name=target_sym,
                    qualified_name=target_sym,
                    start_byte=0,
                    end_byte=20,
                    start_line=0,
                    start_column=0,
                    end_line=0,
                    end_column=20,
                    metadata={"statement": f"from mod_{f_idx - 1} import {target_sym}"},
                )
            )

        files_payload.append({
            "file_id": f_id,
            "relative_path": rel_path,
            "language": "python",
            "ast_nodes": [],
            "entities": entities,
        })

    t0 = time.perf_counter()
    result = engine.analyze_scan(scan_id="scan_bench_10k", files_payload=files_payload)
    duration = time.perf_counter() - t0

    total_symbols = len(result.symbols)
    throughput = total_symbols / duration if duration > 0 else 0

    print("\n" + "=" * 60)
    print("IBM BOB PHASE 3 SYMBOL ENGINE PERFORMANCE BENCHMARK")
    print("=" * 60)
    print(f"  Total Modules Analyzed:  {len(result.modules)}")
    print(f"  Total Symbols Processed: {total_symbols:,}")
    print(f"  Total Dependencies:      {len(result.dependencies):,}")
    print(f"  Total Wall-Clock Time:   {duration:.3f} s")
    print(f"  Symbol Throughput:       {throughput:,.1f} symbols/sec")
    print(f"  Internal Resolution Time:{result.duration_ms:.2f} ms")
    print("=" * 60)

    assert total_symbols >= 10,000
    assert duration < 5.0  # Must process 10,000 symbols in under 5 seconds
