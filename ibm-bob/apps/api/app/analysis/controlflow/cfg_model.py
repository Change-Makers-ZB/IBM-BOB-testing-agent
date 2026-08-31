"""In-memory domain dataclasses for Phase 5 Control Flow Intelligence Engine."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field
from typing import Any

from app.models.cfg import BlockType, BranchType, EdgeType


def det_cfg_id(scan_id: str, file_id: str, symbol_id: str | None, name: str) -> str:
    """Generate a deterministic UUID string for a ControlFlowGraph."""
    raw = f"{scan_id}:{file_id}:{symbol_id or 'anon'}:{name}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


def det_block_id(cfg_id: str, sequence_number: int, block_type: str) -> str:
    """Generate a deterministic UUID string for a BasicBlock."""
    raw = f"{cfg_id}:{sequence_number}:{block_type}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


def det_edge_id(cfg_id: str, source_block_id: str, target_block_id: str, edge_type: str) -> str:
    """Generate a deterministic UUID string for a ControlFlowEdge."""
    raw = f"{cfg_id}:{source_block_id}:{target_block_id}:{edge_type}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


@dataclass
class BasicBlock:
    """A sequence of statements with one entry and one or more exits."""

    block_id: str
    cfg_id: str
    sequence_number: int
    node_ids: list[str] = field(default_factory=list)
    statement_count: int = 0
    start_line: int = 0
    start_column: int = 0
    end_line: int = 0
    end_column: int = 0
    block_type: str = BlockType.NORMAL.value
    is_entry: bool = False
    is_exit: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def add_node(self, node_id: str, start_line: int = 0, start_col: int = 0, end_line: int = 0, end_col: int = 0) -> None:
        self.node_ids.append(node_id)
        self.statement_count += 1
        if self.statement_count == 1:
            self.start_line = start_line
            self.start_column = start_col
        self.end_line = max(self.end_line, end_line)
        self.end_column = max(self.end_column, end_col)


@dataclass
class ControlFlowEdge:
    """A directed edge representing possible execution transition between BasicBlocks."""

    edge_id: str
    cfg_id: str
    source_block_id: str
    target_block_id: str
    edge_type: str = EdgeType.SEQUENTIAL.value
    condition: str | None = None
    condition_node_id: str | None = None
    label: str | None = None
    source_location: int = 0
    target_location: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Branch:
    """A conditional decision point within a CFG."""

    branch_id: str
    cfg_id: str
    condition_node_id: str | None = None
    source_location: int = 0
    true_target: str | None = None
    false_target: str | None = None
    branch_type: str = BranchType.IF.value
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Loop:
    """A natural loop in a CFG."""

    loop_id: str
    cfg_id: str
    header_block_id: str
    body_blocks: list[str] = field(default_factory=list)
    exit_blocks: list[str] = field(default_factory=list)
    back_edges: list[str] = field(default_factory=list)
    nesting_level: int = 1
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class PathCondition:
    """A branch predicate along an execution path."""

    condition_id: str
    expression_node_id: str | None = None
    expression_text: str = ""
    branch_type: str = BranchType.IF.value
    source_location: int = 0
    polarity: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ControlTransfer:
    """Represents an explicit non-sequential transfer of control (return, throw, break, continue)."""

    transfer_type: str
    source_block_id: str
    target_block_id: str | None = None
    label: str | None = None


@dataclass
class CFGDiagnostic:
    """Diagnostic issue detected during CFG construction."""

    diagnostic_id: str
    cfg_id: str
    severity: str
    message: str
    block_id: str | None = None
    node_id: str | None = None
    line: int = 0


@dataclass
class CFGMetric:
    """Calculated metrics for a Control Flow Graph."""

    total_basic_blocks: int = 0
    total_edges: int = 0
    total_branches: int = 0
    total_loops: int = 0
    cyclomatic_complexity: int = 1
    risk_level: str = "LOW"
    unreachable_blocks: int = 0


@dataclass
class ControlFlowGraph:
    """In-memory Control Flow Graph representation."""

    cfg_id: str
    scan_id: str
    file_id: str
    symbol_id: str | None
    name: str
    entry_block_id: str
    exit_block_id: str
    blocks: dict[str, BasicBlock] = field(default_factory=dict)
    edges: list[ControlFlowEdge] = field(default_factory=list)
    branches: list[Branch] = field(default_factory=list)
    loops: list[Loop] = field(default_factory=list)
    diagnostics: list[CFGDiagnostic] = field(default_factory=list)
    metrics: CFGMetric = field(default_factory=CFGMetric)
    metadata: dict[str, Any] = field(default_factory=dict)
