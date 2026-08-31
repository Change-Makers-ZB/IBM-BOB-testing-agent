"""
Extensible Node Types enumeration for Unified Code Knowledge Graph.
"""

from __future__ import annotations

from enum import Enum


class KnowledgeGraphNodeType(str, Enum):
    """Canonical Node Types in UCKG."""

    PROJECT = "PROJECT"
    REPOSITORY = "REPOSITORY"
    PACKAGE = "PACKAGE"
    MODULE = "MODULE"
    FILE = "FILE"
    DIRECTORY = "DIRECTORY"

    AST_NODE = "AST_NODE"
    FUNCTION = "FUNCTION"
    METHOD = "METHOD"
    CLASS = "CLASS"
    INTERFACE = "INTERFACE"
    ENUM = "ENUM"
    STRUCT = "STRUCT"

    VARIABLE = "VARIABLE"
    CONSTANT = "CONSTANT"
    PARAMETER = "PARAMETER"
    FIELD = "FIELD"
    PROPERTY = "PROPERTY"
    TYPE = "TYPE"

    SYMBOL = "SYMBOL"
    REFERENCE = "REFERENCE"
    IMPORT = "IMPORT"
    EXPORT = "EXPORT"
    DEPENDENCY = "DEPENDENCY"

    CALL_SITE = "CALL_SITE"
    BASIC_BLOCK = "BASIC_BLOCK"
    BRANCH = "BRANCH"
    LOOP = "LOOP"
    EXCEPTION_HANDLER = "EXCEPTION_HANDLER"
    PATH_CONDITION = "PATH_CONDITION"

    DEFINITION = "DEFINITION"
    USE = "USE"
    DATA_FLOW_POINT = "DATA_FLOW_POINT"

    ENTRY_POINT = "ENTRY_POINT"
    EXTERNAL_PACKAGE = "EXTERNAL_PACKAGE"
    STANDARD_LIBRARY = "STANDARD_LIBRARY"
    CONFIGURATION = "CONFIGURATION"

    TEST = "TEST"
    TEST_SUITE = "TEST_SUITE"
    DOCUMENTATION = "DOCUMENTATION"

    UNKNOWN = "UNKNOWN"

    @classmethod
    def from_str(cls, val: str) -> KnowledgeGraphNodeType:
        val_upper = val.upper()
        for item in cls:
            if item.value == val_upper:
                return item
        return cls.UNKNOWN
