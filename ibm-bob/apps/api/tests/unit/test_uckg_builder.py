"""
Unit tests for UCKG Builder and Canonical Identity Registry.
"""

import pytest
import uuid
from app.analysis.uckg.canonical_registry import (
    CanonicalIdentityRegistry,
    generate_canonical_key,
    generate_deterministic_node_id,
    generate_deterministic_edge_id,
)
from app.analysis.uckg.node_types import KnowledgeGraphNodeType
from app.analysis.uckg.edge_types import KnowledgeGraphEdgeType


def test_canonical_key_generation():
    key1 = generate_canonical_key("FUNCTION", "PaymentService.process", "app/payment.py", 15)
    key2 = generate_canonical_key("function", "PaymentService.process", "app\\payment.py", 15)
    assert key1 == key2
    assert "FUNCTION::app/payment.py::PaymentService.process" == key1


def test_deterministic_ids():
    scan_id = str(uuid.uuid4())
    key = "FUNCTION::app/payment.py::PaymentService.process::15"
    id1 = generate_deterministic_node_id(scan_id, key)
    id2 = generate_deterministic_node_id(scan_id, key)
    assert id1 == id2


def test_canonical_identity_registry():
    scan_id = str(uuid.uuid4())
    registry = CanonicalIdentityRegistry(scan_id)

    key = "FUNCTION::app/payment.py::process::10"
    node_id1, is_new1 = registry.get_or_create_node_id(key, entity_ref="sym-123")
    assert is_new1 is True

    node_id2, is_new2 = registry.get_or_create_node_id(key, entity_ref="sym-123")
    assert is_new2 is False
    assert node_id1 == node_id2


def test_node_and_edge_types_enum():
    assert KnowledgeGraphNodeType.from_str("function") == KnowledgeGraphNodeType.FUNCTION
    assert KnowledgeGraphNodeType.from_str("nonexistent") == KnowledgeGraphNodeType.UNKNOWN
    assert KnowledgeGraphEdgeType.from_str("calls") == KnowledgeGraphEdgeType.CALLS
    assert KnowledgeGraphEdgeType.from_str("invalid") == KnowledgeGraphEdgeType.UNKNOWN_RELATIONSHIP
