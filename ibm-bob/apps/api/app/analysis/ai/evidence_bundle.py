"""
Evidence Bundle Data Structure for Phase 9 ACRE.

Collects, ranks, and bounds evidence retrieved across Phases 1-8.
Generates SHA256 provenance fingerprints to guarantee context reproducibility.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SourceEvidence:
    """Source code snippet evidence item."""

    file_id: str
    file_path: str
    start_line: int
    end_line: int
    content: str
    symbol_id: str | None = None
    reason: str = "Target Entity Source Code"


@dataclass
class EvidenceBundle:
    """Bounded, ranked collection of static analysis evidence items."""

    bundle_id: str
    scan_id: str
    query: str
    source_snippets: list[dict[str, Any]] = field(default_factory=list)
    symbols: list[dict[str, Any]] = field(default_factory=list)
    relationships: list[dict[str, Any]] = field(default_factory=list)
    call_paths: list[dict[str, Any]] = field(default_factory=list)
    control_paths: list[dict[str, Any]] = field(default_factory=list)
    data_paths: list[dict[str, Any]] = field(default_factory=list)
    logic_findings: list[dict[str, Any]] = field(default_factory=list)
    graph_nodes: list[dict[str, Any]] = field(default_factory=list)
    graph_edges: list[dict[str, Any]] = field(default_factory=list)
    contracts: list[dict[str, Any]] = field(default_factory=list)
    conditions: list[dict[str, Any]] = field(default_factory=list)
    provenance_fingerprint: str = ""
    limitations: list[str] = field(default_factory=list)

    def compute_fingerprint(self) -> str:
        """Compute SHA256 provenance fingerprint of evidence."""
        payload = {
            "scan_id": self.scan_id,
            "symbols": [s.get("id") for s in self.symbols],
            "findings": [f.get("id") for f in self.logic_findings],
            "nodes": [n.get("id") for n in self.graph_nodes],
            "edges": [e.get("id") for e in self.graph_edges],
        }
        raw_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
        self.provenance_fingerprint = hashlib.sha256(raw_bytes).hexdigest()
        return self.provenance_fingerprint

    def enforce_budget(
        self,
        max_nodes: int = 50,
        max_edges: int = 100,
        max_snippets: int = 10,
        max_findings: int = 20,
    ) -> None:
        """Enforce strict context window budgets."""
        self.graph_nodes = self.graph_nodes[:max_nodes]
        self.graph_edges = self.graph_edges[:max_edges]
        self.source_snippets = self.source_snippets[:max_snippets]
        self.logic_findings = self.logic_findings[:max_findings]
        self.compute_fingerprint()
