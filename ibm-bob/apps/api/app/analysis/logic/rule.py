"""
Phase 8: Rule Interface, Evidence & Rule Registry.

Defines the contract for logic rules, context passed to rules, evidence collection,
finding builders, and the central LogicRuleRegistry.
"""

from __future__ import annotations

import abc
import hashlib
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

from app.models.logic_intelligence import FindingSeverity, FindingStatus, LogicCategory


@dataclass
class LogicEvidence:
    """Evidence item supporting a logic analysis finding."""

    evidence_type: str  # 'SOURCE', 'AST', 'SYMBOL', 'CFG', 'DATA_FLOW', 'CONDITION', 'CONTRACT', 'PATH'
    description: str
    location: Optional[Dict[str, Any]] = None
    snippet: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)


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
    project_id: Optional[str] = None
    repository_id: Optional[str] = None
    file_id: Optional[str] = None
    symbol_id: Optional[str] = None
    function_id: Optional[str] = None
    cfg_id: Optional[str] = None
    block_id: Optional[str] = None
    source_location: Optional[Dict[str, Any]] = None
    related_nodes: List[Dict[str, Any]] = field(default_factory=list)
    related_edges: List[Dict[str, Any]] = field(default_factory=list)
    evidence: List[LogicEvidence] = field(default_factory=list)
    conditions: List[str] = field(default_factory=list)
    path: List[Dict[str, Any]] = field(default_factory=list)
    phase_origins: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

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
    findings: List[LogicFindingBuilder] = field(default_factory=list)
    execution_time_ms: float = 0.0
    error_message: Optional[str] = None


@dataclass
class LogicRuleContext:
    """Context object passed to each logic rule during analysis."""

    scan_id: str
    repository_id: str
    project_id: Optional[str] = None
    file_records: List[Any] = field(default_factory=list)
    ast_entities: List[Any] = field(default_factory=list)
    ast_nodes: List[Any] = field(default_factory=list)
    symbols: List[Any] = field(default_factory=list)
    references: List[Any] = field(default_factory=list)
    dependencies: List[Any] = field(default_factory=list)
    call_sites: List[Any] = field(default_factory=list)
    call_edges: List[Any] = field(default_factory=list)
    cfgs: List[Any] = field(default_factory=list)
    cfg_blocks: List[Any] = field(default_factory=list)
    cfg_edges: List[Any] = field(default_factory=list)
    data_defs: List[Any] = field(default_factory=list)
    data_uses: List[Any] = field(default_factory=list)
    def_use_edges: List[Any] = field(default_factory=list)
    kg_nodes: List[Any] = field(default_factory=list)
    kg_edges: List[Any] = field(default_factory=list)


class AbstractLogicRule(abc.ABC):
    """Abstract base class for all independent Phase 8 Logic Analysis Rules."""

    rule_id: str
    rule_name: str
    category: str
    description: str
    severity: str = FindingSeverity.MEDIUM.value
    version: str = "1.0.0"
    language: Optional[str] = None
    enabled: bool = True

    @abc.abstractmethod
    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        """Execute logic rule analysis against the provided context."""
        pass


class LogicRuleRegistry:
    """Central thread-safe registry of all registered logic rules."""

    _rules: Dict[str, AbstractLogicRule] = {}

    @classmethod
    def register(cls, rule: AbstractLogicRule) -> None:
        cls._rules[rule.rule_id] = rule

    @classmethod
    def get_rule(cls, rule_id: str) -> Optional[AbstractLogicRule]:
        return cls._rules.get(rule_id)

    @classmethod
    def list_rules(cls, category: Optional[str] = None, language: Optional[str] = None) -> List[AbstractLogicRule]:
        rules = list(cls._rules.values())
        if category:
            rules = [r for r in rules if r.category == category]
        if language:
            rules = [r for r in rules if r.language is None or r.language.lower() == language.lower()]
        return rules
