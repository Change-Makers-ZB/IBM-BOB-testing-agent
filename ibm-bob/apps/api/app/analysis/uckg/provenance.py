"""
Provenance Tracking System for Unified Code Knowledge Graph.

Attaches origin analysis phase, supporting phases, source locations, confidence levels,
and resolution status to every graph node and edge.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class NodeProvenance:
    """Provenance metadata for a Knowledge Graph Node."""

    primary_phase: str
    supporting_phases: List[str] = field(default_factory=list)
    source_file_id: Optional[str] = None
    source_file_path: Optional[str] = None
    start_line: Optional[int] = None
    start_column: Optional[int] = None
    end_line: Optional[int] = None
    end_column: Optional[int] = None
    semantic_status: str = "RESOLVED"
    confidence: str = "HIGH"
    origin_entity_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "primary_phase": self.primary_phase,
            "supporting_phases": self.supporting_phases,
            "source_file_id": self.source_file_id,
            "source_file_path": self.source_file_path,
            "start_line": self.start_line,
            "start_column": self.start_column,
            "end_line": self.end_line,
            "end_column": self.end_column,
            "semantic_status": self.semantic_status,
            "confidence": self.confidence,
            "origin_entity_id": self.origin_entity_id,
            "metadata": self.metadata,
        }


@dataclass
class EdgeProvenance:
    """Provenance metadata for a Knowledge Graph Edge."""

    primary_phase: str
    supporting_phases: List[str] = field(default_factory=list)
    source_file_id: Optional[str] = None
    source_line: Optional[int] = None
    source_column: Optional[int] = None
    target_file_id: Optional[str] = None
    target_line: Optional[int] = None
    target_column: Optional[int] = None
    resolution_status: str = "EXACT"
    confidence: str = "HIGH"
    condition: Optional[str] = None
    evidence: Optional[str] = None
    call_site_id: Optional[str] = None
    cfg_id: Optional[str] = None
    def_use_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "primary_phase": self.primary_phase,
            "supporting_phases": self.supporting_phases,
            "source_file_id": self.source_file_id,
            "source_line": self.source_line,
            "source_column": self.source_column,
            "target_file_id": self.target_file_id,
            "target_line": self.target_line,
            "target_column": self.target_column,
            "resolution_status": self.resolution_status,
            "confidence": self.confidence,
            "condition": self.condition,
            "evidence": self.evidence,
            "call_site_id": self.call_site_id,
            "cfg_id": self.cfg_id,
            "def_use_id": self.def_use_id,
            "metadata": self.metadata,
        }
