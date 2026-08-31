"""
Unit tests for Phase 9 Query Understanding Engine.
"""

import pytest
from app.analysis.ai.query_understanding import QueryUnderstandingEngine
from app.models.ai_reasoning import ReasoningMode


def test_query_understanding_modes():
    engine = QueryUnderstandingEngine()

    qu1 = engine.analyze("Explain what user_checkout function does")
    assert qu1.mode == ReasoningMode.EXPLAIN.value
    assert "user_checkout" in qu1.target_entities

    qu2 = engine.analyze("Trace how user input reaches the database sink")
    assert qu2.mode == ReasoningMode.TRACE.value

    qu3 = engine.analyze("What breaks if I change PaymentService?")
    assert qu3.mode == ReasoningMode.IMPACT.value
    assert "PaymentService" in qu3.target_entities

    qu4 = engine.analyze("Why is this branch unreachable in logic analysis?")
    assert qu4.mode == ReasoningMode.LOGIC.value

    qu5 = engine.analyze("Explain overall system architecture and module boundaries")
    assert qu5.mode == ReasoningMode.ARCHITECTURE.value
