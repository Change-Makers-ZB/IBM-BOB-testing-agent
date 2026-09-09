"""
Phase 8: Rule Interface, Evidence & Rule Registry.

Defines the contract for logic rules, context passed to rules, evidence collection,
finding builders, and the central LogicRuleRegistry.
"""

from __future__ import annotations

import abc
import hashlib
from dataclasses import dataclass, field
from typing import Any

from app.models.logic_intelligence import FindingSeverity, FindingStatus


@dataclass
class LogicEvidence:
    """Evidence item supporting a logic analysis finding."""

    evidence_type: str  # 'SOURCE', 'AST', 'SYMBOL', 'CFG', 'DATA_FLOW', 'CONDITION', 'CONTRACT', 'PATH'
    description: str
    location: dict[str, Any] | None = None
    snippet: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class LogicFindingBuilder:
    """Builder pattern for constructing verified LogicFinding instances."""

    scan_id: str
    rule_id: str
    finding_type: str
    category: str
    title: str
    description: str
    reason: str
    severity: str = FindingSeverity.MEDIUM.value
    confidence: float = 1.0
    status: str = FindingStatus.CONFIRMED.value
    project_id: str | None = None
    repository_id: str | None = None
    file_id: str | None = None
    symbol_id: str | None = None
    function_id: str | None = None
    cfg_id: str | None = None
    block_id: str | None = None
    source_location: dict[str, Any] | None = None
    related_nodes: list[dict[str, Any]] = field(default_factory=list)
    related_edges: list[dict[str, Any]] = field(default_factory=list)
    evidence: list[LogicEvidence] = field(default_factory=list)
    conditions: list[str] = field(default_factory=list)
    path: list[dict[str, Any]] = field(default_factory=list)
    phase_origins: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def generate_fingerprint(self) -> str:
        """Generate a stable semantic fingerprint for finding deduplication across scans."""
        loc_str = ""
        if self.source_location:
            loc_str = f"{self.source_location.get('file_path', '')}:{self.source_location.get('line', '')}"
        
        raw_key = f"{self.rule_id}|{self.finding_type}|{self.symbol_id or ''}|{loc_str}|{self.title}"
        return hashlib.sha256(raw_key.encode('utf-8')).hexdigest()


@dataclass
class LogicRuleResult:
    """Result returned by a single LogicRule execution."""

    rule_id: str
    status: str  # 'COMPLETED', 'PARTIAL', 'SKIPPED', 'UNSUPPORTED', 'FAILED'
    findings: list[LogicFindingBuilder] = field(default_factory=list)
    execution_time_ms: float = 0.0
    error_message: str | None = None


@dataclass
class LogicRuleContext:
    """Context object passed to each logic rule during analysis."""

    scan_id: str
    repository_id: str
    project_id: str | None = None
    file_records: list[Any] = field(default_factory=list)
    ast_entities: list[Any] = field(default_factory=list)
    ast_nodes: list[Any] = field(default_factory=list)
    symbols: list[Any] = field(default_factory=list)
    references: list[Any] = field(default_factory=list)
    dependencies: list[Any] = field(default_factory=list)
    call_sites: list[Any] = field(default_factory=list)
    call_edges: list[Any] = field(default_factory=list)
    cfgs: list[Any] = field(default_factory=list)
    cfg_blocks: list[Any] = field(default_factory=list)
    cfg_edges: list[Any] = field(default_factory=list)
    data_defs: list[Any] = field(default_factory=list)
    data_uses: list[Any] = field(default_factory=list)
    def_use_edges: list[Any] = field(default_factory=list)
    kg_nodes: list[Any] = field(default_factory=list)
    kg_edges: list[Any] = field(default_factory=list)


class AbstractLogicRule(abc.ABC):
    """Abstract base class for all independent Phase 8 Logic Analysis Rules."""

    rule_id: str
    rule_name: str
    category: str
    description: str
    severity: str = FindingSeverity.MEDIUM.value
    version: str = "1.0.0"
    language: str | None = None
    enabled: bool = True

    @abc.abstractmethod
    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        """Execute logic rule analysis against the provided context."""
        pass


class LogicRuleRegistry:
    """Central thread-safe registry of all registered logic rules."""

    _rules: dict[str, AbstractLogicRule] = {}

    @classmethod
    def register(cls, rule: AbstractLogicRule) -> None:
        cls._rules[rule.rule_id] = rule

    @classmethod
    def get_rule(cls, rule_id: str) -> AbstractLogicRule | None:
        return cls._rules.get(rule_id)

    @classmethod
    def list_rules(cls, category: str | None = None, language: str | None = None) -> list[AbstractLogicRule]:
        rules = list(cls._rules.values())
        if category:
            rules = [r for r in rules if r.category == category]
        if language:
            rules = [r for r in rules if r.language is None or r.language.lower() == language.lower()]
        return rules
