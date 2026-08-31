"""
Unit tests for Phase 8 Logic Analysis Rules.
"""

import pytest
from app.analysis.logic.rule import LogicRuleContext, LogicRuleRegistry
from app.analysis.logic.rules.unreachable_code import UnreachableCodeRule
from app.analysis.logic.rules.constant_condition import ConstantConditionRule
from app.analysis.logic.rules.contradictory_condition import ContradictoryConditionRule
from app.models.program_entity import ProgramEntity


def test_rule_registry():
    rules = LogicRuleRegistry.list_rules()
    assert len(rules) >= 13
    assert LogicRuleRegistry.get_rule("LIE-001") is not None


def test_constant_condition_rule():
    rule = ConstantConditionRule()
    entity = ProgramEntity(
        id="ent1",
        file_id="file1",
        parser_run_id="run1",
        language="python",
        entity_type="IF_STATEMENT",
        name="if_stmt",
        qualified_name="test.if_stmt",
        start_line=10,
        start_column=0,
        end_line=12,
        end_column=0,
        entity_metadata={"condition": "True"},
    )
    ctx = LogicRuleContext(scan_id="scan1", repository_id="repo1", ast_entities=[entity])
    res = rule.analyze(ctx)
    assert res.status == "COMPLETED"
    assert len(res.findings) == 1
    assert res.findings[0].finding_type == "CONSTANT_CONDITION"


def test_contradictory_condition_rule():
    rule = ContradictoryConditionRule()
    entity = ProgramEntity(
        id="ent2",
        file_id="file1",
        parser_run_id="run1",
        language="python",
        entity_type="IF_STATEMENT",
        name="if_stmt_contra",
        qualified_name="test.if_stmt_contra",
        start_line=20,
        start_column=0,
        end_line=25,
        end_column=0,
        entity_metadata={"condition": "x > 10 and x < 5"},
    )
    ctx = LogicRuleContext(scan_id="scan1", repository_id="repo1", ast_entities=[entity])
    res = rule.analyze(ctx)
    assert res.status == "COMPLETED"
    assert len(res.findings) == 1
    assert res.findings[0].finding_type == "IMPOSSIBLE_CONDITION"
