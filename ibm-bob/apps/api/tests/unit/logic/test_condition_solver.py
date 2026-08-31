"""
Unit tests for Phase 8 ConditionSolver & LanguageTruthinessModel.
"""

import pytest
from app.analysis.logic.condition_solver import ConditionSolver, LanguageTruthinessModel


def test_truthiness_model():
    assert LanguageTruthinessModel.is_falsy_literal("False", "python")
    assert LanguageTruthinessModel.is_falsy_literal("0", "python")
    assert LanguageTruthinessModel.is_falsy_literal("None", "python")
    assert LanguageTruthinessModel.is_falsy_literal("false", "javascript")
    assert LanguageTruthinessModel.is_falsy_literal("undefined", "javascript")

    assert LanguageTruthinessModel.is_truthy_literal("True", "python")
    assert LanguageTruthinessModel.is_truthy_literal("true", "javascript")


def test_parse_atomic_condition():
    c1 = ConditionSolver.parse_atomic_condition("x > 10")
    assert c1 is not None
    assert c1.variable == "x"
    assert c1.operator == ">"
    assert c1.value == 10

    c2 = ConditionSolver.parse_atomic_condition("x is None")
    assert c2 is not None
    assert c2.variable == "x"
    assert c2.operator == "IS_NULL"


def test_contradictory_conditions():
    c1 = ConditionSolver.parse_atomic_condition("x > 10")
    c2 = ConditionSolver.parse_atomic_condition("x < 5")
    is_contra, reason = ConditionSolver.is_contradictory_pair(c1, c2)
    assert is_contra is True
    assert "No value" in reason

    c3 = ConditionSolver.parse_atomic_condition("x == 10")
    c4 = ConditionSolver.parse_atomic_condition("x != 10")
    is_contra2, reason2 = ConditionSolver.is_contradictory_pair(c3, c4)
    assert is_contra2 is True


def test_subsumed_conditions():
    c1 = ConditionSolver.parse_atomic_condition("x > 0")
    c2 = ConditionSolver.parse_atomic_condition("x > 10")
    is_sub, reason = ConditionSolver.is_subsumed(c1, c2)
    assert is_sub is True
    assert "Preceding branch" in reason
