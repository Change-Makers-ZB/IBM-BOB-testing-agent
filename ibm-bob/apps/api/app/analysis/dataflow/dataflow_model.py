"""Domain models for Phase 6 Data Flow Intelligence Engine."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DefinitionType(str, Enum):
    """15 categories of symbol definition operations."""

    ASSIGNMENT = "ASSIGNMENT"
    DECLARATION = "DECLARATION"
    PARAMETER = "PARAMETER"
    INITIALIZATION = "INITIALIZATION"
    REASSIGNMENT = "REASSIGNMENT"
    AUGMENTED_ASSIGNMENT = "AUGMENTED_ASSIGNMENT"
    DESTRUCTURING = "DESTRUCTURING"
    LOOP_VARIABLE = "LOOP_VARIABLE"
    EXCEPTION_VARIABLE = "EXCEPTION_VARIABLE"
    IMPORT_BINDING = "IMPORT_BINDING"
    RETURN_VALUE = "RETURN_VALUE"
    FIELD_ASSIGNMENT = "FIELD_ASSIGNMENT"
    PROPERTY_ASSIGNMENT = "PROPERTY_ASSIGNMENT"
    COLLECTION_ASSIGNMENT = "COLLECTION_ASSIGNMENT"
    UNKNOWN = "UNKNOWN"


class UseType(str, Enum):
    """11 categories of symbol read operations."""

    READ = "READ"
    CONDITION = "CONDITION"
    ARGUMENT = "ARGUMENT"
    RETURN = "RETURN"
    RECEIVER = "RECEIVER"
    INDEX = "INDEX"
    ATTRIBUTE = "ATTRIBUTE"
    ITERATION = "ITERATION"
    EXPRESSION = "EXPRESSION"
    EXCEPTION = "EXCEPTION"
    PATTERN = "PATTERN"
    UNKNOWN = "UNKNOWN"


class DataFlowAnalysisType(str, Enum):
    """Categories of data flow static analysis."""

    REACHING_DEFINITIONS = "REACHING_DEFINITIONS"
    LIVE_VARIABLES = "LIVE_VARIABLES"
    AVAILABLE_DEFINITIONS = "AVAILABLE_DEFINITIONS"
    DEF_USE = "DEF_USE"
    USE_DEF = "USE_DEF"
    COPY_FLOW = "COPY_FLOW"
    CONSTANT_FLOW = "CONSTANT_FLOW"
    PARAMETER_FLOW = "PARAMETER_FLOW"
    RETURN_FLOW = "RETURN_FLOW"
    FIELD_FLOW = "FIELD_FLOW"
    COLLECTION_FLOW = "COLLECTION_FLOW"
    INTERPROCEDURAL_FLOW = "INTERPROCEDURAL_FLOW"


class DataDependencyType(str, Enum):
    """Categories of value flow relationships between program elements."""

    DIRECT_DATA_FLOW = "DIRECT_DATA_FLOW"
    ASSIGNMENT_FLOW = "ASSIGNMENT_FLOW"
    TRANSFORMATION_FLOW = "TRANSFORMATION_FLOW"
    ARGUMENT_FLOW = "ARGUMENT_FLOW"
    PARAMETER_FLOW = "PARAMETER_FLOW"
    RETURN_FLOW = "RETURN_FLOW"
    FIELD_FLOW = "FIELD_FLOW"
    INDEX_FLOW = "INDEX_FLOW"
    COLLECTION_FLOW = "COLLECTION_FLOW"
    CLOSURE_FLOW = "CLOSURE_FLOW"
    GLOBAL_FLOW = "GLOBAL_FLOW"
    CONSTANT_FLOW = "CONSTANT_FLOW"
    EXCEPTION_FLOW = "EXCEPTION_FLOW"
    ASYNC_FLOW = "ASYNC_FLOW"
    GENERATOR_FLOW = "GENERATOR_FLOW"
    UNKNOWN_FLOW = "UNKNOWN_FLOW"


class DataFlowConfidence(str, Enum):
    """Confidence tiers for data-flow edge resolution."""

    EXACT = "EXACT"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class DataFlowStatus(str, Enum):
    """Semantic status of a data-flow relationship."""

    RESOLVED = "RESOLVED"
    POSSIBLE = "POSSIBLE"
    AMBIGUOUS = "AMBIGUOUS"
    UNKNOWN = "UNKNOWN"
    DYNAMIC = "DYNAMIC"
    UNSUPPORTED = "UNSUPPORTED"


@dataclass
class DataDefinition:
    """Represents a location in code where a symbol's value is defined or updated."""

    definition_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str = ""
    cfg_id: str = ""
    block_id: str = ""
    symbol_id: str = ""
    symbol_name: str = ""
    source_node_id: str | None = None
    definition_type: str = DefinitionType.ASSIGNMENT.value
    source_line: int = 0
    source_column: int = 0
    expression_node_id: str | None = None
    metadata_json: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataUse:
    """Represents a location in code where a symbol's value is read or evaluated."""

    use_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str = ""
    cfg_id: str = ""
    block_id: str = ""
    symbol_id: str = ""
    symbol_name: str = ""
    source_node_id: str | None = None
    use_type: str = UseType.READ.value
    source_line: int = 0
    source_column: int = 0
    expression_node_id: str | None = None
    metadata_json: dict[str, Any] = field(default_factory=dict)


@dataclass
class DefUseChain:
    """Explicit def-to-use reaching relationship."""

    chain_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str = ""
    definition_id: str = ""
    use_id: str = ""
    symbol_id: str = ""
    cfg_id: str = ""
    block_id: str = ""
    metadata_json: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataFlowFact:
    """A data-flow analysis fact computed at a specific basic block or point."""

    fact_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str = ""
    cfg_id: str = ""
    analysis_type: str = DataFlowAnalysisType.REACHING_DEFINITIONS.value
    symbol_id: str = ""
    block_id: str = ""
    definition_id: str | None = None
    use_id: str | None = None
    state: str = "GEN"  # GEN, KILL, IN, OUT, LIVE_IN, LIVE_OUT
    source_location: str = ""
    metadata_json: dict[str, Any] = field(default_factory=dict)


@dataclass
class DataFlowEdge:
    """Directed value transfer edge between definitions, uses, arguments, or parameters."""

    edge_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str = ""
    source_entity_id: str = ""
    target_entity_id: str = ""
    edge_type: str = DataDependencyType.DIRECT_DATA_FLOW.value
    source_symbol_id: str | None = None
    target_symbol_id: str | None = None
    source_node_id: str | None = None
    target_node_id: str | None = None
    source_line: int = 0
    target_line: int = 0
    confidence: str = DataFlowConfidence.EXACT.value
    status: str = DataFlowStatus.RESOLVED.value
    condition: str | None = None
    metadata_json: dict[str, Any] = field(default_factory=dict)


@dataclass
class VariableLifetime:
    """Lifetime metrics and live ranges for a symbol."""

    symbol_id: str = ""
    symbol_name: str = ""
    scan_id: str = ""
    cfg_id: str = ""
    start_block_id: str | None = None
    end_block_id: str | None = None
    first_definition_line: int = 0
    last_use_line: int = 0
    live_blocks: list[str] = field(default_factory=list)
    dead_ranges: list[dict[str, Any]] = field(default_factory=list)
    is_live_at_exit: bool = False


@dataclass
class ClosureCapture:
    """Metadata tracking closure capture of outer symbols in inner functions."""

    capture_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str = ""
    outer_symbol_id: str = ""
    inner_symbol_id: str = ""
    captured_symbol_name: str = ""
    source_location: str = ""
    capture_type: str = "READ"  # READ, WRITE


@dataclass
class FunctionDataFlowSummary:
    """Interprocedural data-flow summary for a function symbol."""

    symbol_id: str = ""
    function_name: str = ""
    scan_id: str = ""
    parameters: list[str] = field(default_factory=list)
    return_dependencies: list[str] = field(default_factory=list)
    global_reads: list[str] = field(default_factory=list)
    global_writes: list[str] = field(default_factory=list)
    field_reads: list[str] = field(default_factory=list)
    field_writes: list[str] = field(default_factory=list)
    may_throw: bool = False
    data_flow_edges_count: int = 0
    metadata_json: dict[str, Any] = field(default_factory=dict)
