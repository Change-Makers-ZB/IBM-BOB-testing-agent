"""Performance benchmark suite for IBM BOB Phase 2 AST Engine.

Parses 1,000+ synthetic source files across supported languages in parallel/batch,
measuring files/sec, parse latency percentiles (P50, P95), node generation throughput,
and memory overhead.
"""

from __future__ import annotations

import os
import psutil
import time
import pytest
import numpy as np

from app.analysis.ast.normalization.normalizer import NormalizationEngine
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.registry_setup import get_parser_registry

SAMPLE_PYTHON = b"""
import os
import sys

class DataProcessor:
    def __init__(self, name: str, value: int):
        self.name = name
        self.value = value

    def compute(self) -> int:
        res = 0
        for i in range(10):
            res += self.value * i
        return res

def helper_func(x: float) -> float:
    return x ** 2.0
"""

SAMPLE_TS = b"""
export interface Config {
    env: string;
    port: number;
}

export class AppServer {
    private port: number;
    constructor(cfg: Config) {
        this.port = cfg.port;
    }
    public start(): void {
        console.log(`Server starting on ${this.port}`);
    }
}
"""

SAMPLE_JAVA = b"""
package com.ibm.bob.benchmark;

import java.util.List;
import java.util.ArrayList;

public class BenchmarkWorker {
    private final String id;
    public BenchmarkWorker(String id) {
        this.id = id;
    }
    public void process(List<String> items) {
        for (String item : items) {
            System.out.println(item);
        }
    }
}
"""

SAMPLE_CS = b"""
namespace IBM.Bob.Benchmark;

public class WorkerProcess
{
    public string WorkerId { get; set; }
    public async Task<int> RunAsync()
    {
        await Task.Delay(10);
        return 42;
    }
}
"""

SAMPLE_GO = b"""
package benchmark

import "sync"

type Worker struct {
    ID string
    mu sync.Mutex
}

func (w *Worker) Process() int {
    w.mu.Lock()
    defer w.mu.Unlock()
    return 100
}
"""


def test_ast_engine_1000_files_benchmark():
    registry = get_parser_registry()
    normalizer = NormalizationEngine()
    process = psutil.Process(os.getpid())

    mem_before = process.memory_info().rss / (1024 * 1024)

    # Prepare 1,050 files payload
    templates = [
        ("Python", SAMPLE_PYTHON, ".py"),
        ("TypeScript", SAMPLE_TS, ".ts"),
        ("Java", SAMPLE_JAVA, ".java"),
        ("C#", SAMPLE_CS, ".cs"),
        ("Go", SAMPLE_GO, ".go"),
    ]

    files_count = 1050
    requests = []

    for i in range(files_count):
        lang, content, ext = templates[i % len(templates)]
        req = ParseRequest(
            file_id=f"bench_f_{i}",
            absolute_path=f"/bench/file_{i}{ext}",
            relative_path=f"file_{i}{ext}",
            source_bytes=content,
            language=lang,
        )
        requests.append((req, lang, ext))

    t_start = time.perf_counter()
    latencies: list[float] = []
    total_nodes = 0
    total_entities = 0

    for i, (req, lang, ext) in enumerate(requests):
        parser = registry.get(lang) or registry.get_by_extension(ext)
        assert parser is not None, f"No parser for {lang}"

        f_t0 = time.perf_counter()
        parse_result = parser.parse(req)
        f_lat = (time.perf_counter() - f_t0) * 1000.0
        latencies.append(f_lat)

        norm_result = normalizer.normalize(
            parse_result=parse_result,
            parser_run_id=f"pr_{i}",
            file_id=f"bench_f_{i}",
            scan_id="scan_bench",
            relative_path=req.relative_path,
            language=lang,
        )

        total_nodes += len(norm_result.ast_nodes)
        total_entities += len(norm_result.entities)

    t_total = time.perf_counter() - t_start
    mem_after = process.memory_info().rss / (1024 * 1024)
    mem_delta = mem_after - mem_before

    files_per_sec = files_count / t_total
    nodes_per_sec = total_nodes / t_total
    avg_latency = float(np.mean(latencies))
    p95_latency = float(np.percentile(latencies, 95))
    p99_latency = float(np.percentile(latencies, 99))

    print("\n" + "=" * 60)
    print("IBM BOB PHASE 2 AST ENGINE PERFORMANCE BENCHMARK")
    print("=" * 60)
    print(f"  Total Files Analyzed:   {files_count:,}")
    print(f"  Total Wall-Clock Time:  {t_total:.3f} s")
    print(f"  Parsing Throughput:     {files_per_sec:,.1f} files/sec")
    print(f"  Node Throughput:        {nodes_per_sec:,.1f} AST nodes/sec")
    print(f"  Total AST Nodes:        {total_nodes:,}")
    print(f"  Total Program Entities: {total_entities:,}")
    print(f"  Average Parse Latency:  {avg_latency:.3f} ms/file")
    print(f"  P95 Parse Latency:      {p95_latency:.3f} ms/file")
    print(f"  P99 Parse Latency:      {p99_latency:.3f} ms/file")
    print(f"  Memory Overhead Delta:  {mem_delta:.2f} MB")
    print("=" * 60)

    assert files_count == 1050
    assert files_per_sec > 50, f"Expected >50 files/sec, got {files_per_sec:.1f}"
    assert total_nodes > 10000
