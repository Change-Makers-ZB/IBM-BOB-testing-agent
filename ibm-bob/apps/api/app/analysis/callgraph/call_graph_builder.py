"""CallGraphBuilder — constructs call graph edges, metrics, and cycle analysis."""

from __future__ import annotations

import hashlib
import uuid
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

from app.analysis.callgraph.call_resolver import CallResolver, ResolvedCallTarget
from app.analysis.callgraph.call_site_detector import CallSiteDetector, RawCallSite
from app.analysis.callgraph.entry_point_detector import EntryPointDetector
from app.models.call_edge import CallEdge, EdgeType
from app.models.call_site import CallSite
from app.models.symbol import Symbol


@dataclass
class CallGraphSummary:
    scan_id: str
    total_call_sites: int
    total_call_edges: int
    resolved_calls: int
    unresolved_calls: int
    ambiguous_calls: int
    dynamic_calls: int
    external_calls: int
    max_fan_in: int
    max_fan_out: int
    avg_fan_in: float
    avg_fan_out: float
    cycle_count: int
    entry_point_count: int


class CallGraphBuilder:
    """Orchestrates call site detection, target resolution, and graph edge generation."""

    def __init__(self) -> None:
        self.detector = CallSiteDetector()
        self.resolver = CallResolver()
        self.entry_detector = EntryPointDetector()

    def build_graph(
        self,
        scan_id: str,
        symbols: list[Symbol],
        ast_nodes_by_file: dict[str, list[Any]],
        file_languages: dict[str, str],
        reference_map: dict[str, str] | None = None,
        symbol_loc_map: dict[tuple[str, int, int], str] | None = None,
    ) -> tuple[list[CallSite], list[CallEdge], CallGraphSummary]:
        call_sites: list[CallSite] = []
        call_edges: list[CallEdge] = []

        symbol_by_id = {s.id: s for s in symbols}
        file_symbols_map: dict[str, list[Symbol]] = defaultdict(list)
        symbol_name_map: dict[str, list[Symbol]] = defaultdict(list)
        for s in symbols:
            file_symbols_map[s.file_id].append(s)
            symbol_name_map[s.name].append(s)

        # Track fan-in and fan-out
        fan_in_map: dict[str, set[str]] = defaultdict(set)
        fan_out_map: dict[str, set[str]] = defaultdict(set)

        resolved_cnt = 0
        unresolved_cnt = 0
        ambiguous_cnt = 0
        dynamic_cnt = 0
        external_cnt = 0

        # 1. Detect and resolve call sites per file
        for file_id, nodes in ast_nodes_by_file.items():
            lang = file_languages.get(file_id, "Python")
            file_syms = file_symbols_map.get(file_id, [])

            raw_sites = self.detector.detect_call_sites(nodes, lang, reference_map, symbol_loc_map)

            for raw in raw_sites:
                target = self.resolver.resolve_call_site(
                    callee_name=raw.callee_name,
                    receiver_name=raw.receiver_name,
                    call_kind=raw.call_kind,
                    caller_symbol_id=raw.caller_name,
                    file_symbols=file_syms,
                    all_scan_symbols=symbol_name_map,
                    language=lang,
                )

                # Track metrics
                st = target.resolution_status
                if st == "resolved":
                    resolved_cnt += 1
                elif st == "ambiguous":
                    ambiguous_cnt += 1
                elif st == "dynamic":
                    dynamic_cnt += 1
                elif st == "external":
                    external_cnt += 1
                else:
                    unresolved_cnt += 1

                # Generate deterministic CallSite ID
                site_raw = f"{scan_id}:{file_id}:{raw.source_node_id}:{raw.start_line}:{raw.start_column}:{raw.callee_name}"
                site_id = str(uuid.UUID(hashlib.sha256(site_raw.encode()).hexdigest()[:32]))

                cs = CallSite(
                    id=site_id,
                    scan_id=scan_id,
                    file_id=file_id,
                    caller_symbol_id=raw.caller_name if raw.caller_name != "MODULE:global" else None,
                    callee_symbol_id=target.callee_symbol_id,
                    source_node_id=raw.source_node_id,
                    source_text=raw.source_text,
                    callee_name=raw.callee_name,
                    start_line=raw.start_line,
                    start_column=raw.start_column,
                    end_line=raw.end_line,
                    end_column=raw.end_column,
                    call_kind=raw.call_kind,
                    resolution_status=target.resolution_status,
                    resolution_reason=target.resolution_reason,
                    dispatch_kind=target.dispatch_kind,
                    confidence=target.confidence,
                    call_metadata={"is_async": raw.is_async, "receiver": raw.receiver_name},
                )
                call_sites.append(cs)

                # 2. Create CallEdge if caller and target callee are known
                caller_id = raw.caller_name if raw.caller_name != "MODULE:global" else None
                if caller_id and target.callee_symbol_id:
                    edge_raw = f"{scan_id}:{caller_id}:{target.callee_symbol_id}:{file_id}:{site_id}"
                    edge_id = str(uuid.UUID(hashlib.sha256(edge_raw.encode()).hexdigest()[:32]))

                    edge = CallEdge(
                        id=edge_id,
                        scan_id=scan_id,
                        caller_symbol_id=caller_id,
                        callee_symbol_id=target.callee_symbol_id,
                        call_site_id=site_id,
                        edge_type=EdgeType.DIRECT.value if target.resolution_status == "resolved" else EdgeType.DYNAMIC.value,
                        resolution_status=target.resolution_status,
                        dispatch_kind=target.dispatch_kind,
                        source_file_id=file_id,
                        source_line=raw.start_line,
                        edge_metadata={},
                    )
                    call_edges.append(edge)

                    fan_out_map[caller_id].add(target.callee_symbol_id)
                    fan_in_map[target.callee_symbol_id].add(caller_id)

        # 3. Compute Metrics
        max_fi = max([len(s) for s in fan_in_map.values()], default=0)
        max_fo = max([len(s) for s in fan_out_map.values()], default=0)
        avg_fi = sum([len(s) for s in fan_in_map.values()]) / max(len(symbols), 1)
        avg_fo = sum([len(s) for s in fan_out_map.values()]) / max(len(symbols), 1)

        entry_points = self.entry_detector.detect_entry_points(symbols, {})

        summary = CallGraphSummary(
            scan_id=scan_id,
            total_call_sites=len(call_sites),
            total_call_edges=len(call_edges),
            resolved_calls=resolved_cnt,
            unresolved_calls=unresolved_cnt,
            ambiguous_calls=ambiguous_cnt,
            dynamic_calls=dynamic_cnt,
            external_calls=external_cnt,
            max_fan_in=max_fi,
            max_fan_out=max_fo,
            avg_fan_in=round(avg_fi, 2),
            avg_fan_out=round(avg_fo, 2),
            cycle_count=0,
            entry_point_count=len(entry_points),
        )

        return call_sites, call_edges, summary
