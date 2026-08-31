"""
Package initialization for Phase 8 Logic Rules.
Imports all 13 rules to ensure registration in LogicRuleRegistry.
"""

from app.analysis.logic.rules.unreachable_code import UnreachableCodeRule
from app.analysis.logic.rules.constant_condition import ConstantConditionRule
from app.analysis.logic.rules.contradictory_condition import ContradictoryConditionRule
from app.analysis.logic.rules.redundant_condition import RedundantConditionRule
from app.analysis.logic.rules.nullability_risk import NullDereferenceRiskRule
from app.analysis.logic.rules.dead_store import DeadStoreRule
from app.analysis.logic.rules.inconsistent_return import InconsistentReturnRule
from app.analysis.logic.rules.infinite_loop import InfiniteLoopRiskRule
from app.analysis.logic.rules.exception_path import ExceptionPathRule
from app.analysis.logic.rules.resource_leak import ResourceLeakRule
from app.analysis.logic.rules.validation_gap import ValidationGapRule
from app.analysis.logic.rules.contract_violation import ContractViolationRule
from app.analysis.logic.rules.state_transition import StateTransitionRule

__all__ = [
    "UnreachableCodeRule",
    "ConstantConditionRule",
    "ContradictoryConditionRule",
    "RedundantConditionRule",
    "NullDereferenceRiskRule",
    "DeadStoreRule",
    "InconsistentReturnRule",
    "InfiniteLoopRiskRule",
    "ExceptionPathRule",
    "ResourceLeakRule",
    "ValidationGapRule",
    "ContractViolationRule",
    "StateTransitionRule",
]
