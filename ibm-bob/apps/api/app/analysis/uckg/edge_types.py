"""
Extensible Edge Types enumeration for Unified Code Knowledge Graph.
"""

from __future__ import annotations

from enum import Enum


class KnowledgeGraphEdgeType(str, Enum):
    """Canonical Edge Types in UCKG."""

    CONTAINS = "CONTAINS"
    LOCATED_IN = "LOCATED_IN"
    DECLARES = "DECLARES"
    DEFINES = "DEFINES"
    REFERENCES = "REFERENCES"
    IMPORTS = "IMPORTS"
    EXPORTS = "EXPORTS"
    DEPENDS_ON = "DEPENDS_ON"
    EXTENDS = "EXTENDS"
    IMPLEMENTS = "IMPLEMENTS"
    OVERRIDES = "OVERRIDES"

    CALLS = "CALLS"
    POSSIBLE_CALL = "POSSIBLE_CALL"
    CONSTRUCTOR_CALL = "CONSTRUCTOR_CALL"
    SUPER_CALL = "SUPER_CALL"
    CALLBACK = "CALLBACK"
    ASYNC_CALL = "ASYNC_CALL"

    FLOWS_TO = "FLOWS_TO"
    BRANCHES_TO = "BRANCHES_TO"
    LOOP_BACK = "LOOP_BACK"
    LOOP_EXIT = "LOOP_EXIT"
    THROWS_TO = "THROWS_TO"
    CATCHES = "CATCHES"
    FINALLY_FLOWS_TO = "FINALLY_FLOWS_TO"

    DEFINES_VALUE = "DEFINES_VALUE"
    USES_VALUE = "USES_VALUE"
    DATA_FLOWS_TO = "DATA_FLOWS_TO"
    ARGUMENT_TO = "ARGUMENT_TO"
    PARAMETER_TO = "PARAMETER_TO"
    RETURNS_TO = "RETURNS_TO"
    FIELD_FLOWS_TO = "FIELD_FLOWS_TO"
    COLLECTION_FLOWS_TO = "COLLECTION_FLOWS_TO"
    CAPTURES = "CAPTURES"
    READS_GLOBAL = "READS_GLOBAL"
    WRITES_GLOBAL = "WRITES_GLOBAL"

    HAS_CONDITION = "HAS_CONDITION"
    HAS_PATH = "HAS_PATH"
    HAS_ENTRY_POINT = "HAS_ENTRY_POINT"
    TESTS = "TESTS"
    DOCUMENTS = "DOCUMENTS"

    UNKNOWN_RELATIONSHIP = "UNKNOWN_RELATIONSHIP"

    @classmethod
    def from_str(cls, val: str) -> KnowledgeGraphEdgeType:
        val_upper = val.upper()
        for item in cls:
            if item.value == val_upper:
                return item
        return cls.UNKNOWN_RELATIONSHIP
