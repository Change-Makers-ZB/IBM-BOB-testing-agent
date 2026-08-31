"""ReferenceExtractor — extracts symbol references/usages from CST/AST nodes."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field
from typing import Any

from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.models.symbol_reference import ReferenceKind, ResolutionStatus


def det_reference_id(scan_id: str, file_id: str, ref_name: str, start_line: int, start_col: int, node_id: str | None = None) -> str:
    """Generate a deterministic UUID string for a SymbolReference."""
    raw = f"{scan_id}:{file_id}:{node_id}:{ref_name}:{start_line}:{start_col}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


@dataclass
class RawReference:
    """Dataclass representing a symbol reference before DB persistence."""
    id: str
    scan_id: str
    file_id: str
    node_id: str | None
    scope_id: str | None
    source_text: str
    referenced_name: str
    reference_kind: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    resolution_status: str = ResolutionStatus.UNRESOLVED.value
    resolved_symbol_id: str | None = None
    resolution_reason: str | None = None
    candidate_count: int = 0
    candidates_json: dict | None = None
    metadata: dict = field(default_factory=dict)


class ReferenceExtractor:
    """Extracts symbol references from ASTNodeRecords."""

    REF_NODE_TYPES = {
        "call": ReferenceKind.CALL.value,
        "call_expression": ReferenceKind.CALL.value,
        "function_call": ReferenceKind.CALL.value,
        "method_invocation": ReferenceKind.CALL.value,
        "type_identifier": ReferenceKind.TYPE_REFERENCE.value,
        "type_annotation": ReferenceKind.TYPE_REFERENCE.value,
        "base_class": ReferenceKind.INHERITANCE.value,
        "attribute_access": ReferenceKind.ATTRIBUTE_ACCESS.value,
        "member_expression": ReferenceKind.ATTRIBUTE_ACCESS.value,
        "decorator": ReferenceKind.DECORATOR_REFERENCE.value,
        "annotation": ReferenceKind.ANNOTATION_REFERENCE.value,
    }

    def extract_references(
        self,
        *,
        scan_id: str,
        file_id: str,
        ast_nodes: list[ASTNodeRecord],
    ) -> list[RawReference]:
        """Extract symbol references from ASTNodeRecords."""
        references: list[RawReference] = []

        for node in ast_nodes:
            ref_kind = self.REF_NODE_TYPES.get(node.node_type)
            if ref_kind:
                ref_name = node.field_name or node.node_type
                r_id = det_reference_id(scan_id, file_id, ref_name, node.start_line, node.start_column, node.id)
                raw_ref = RawReference(
                    id=r_id,
                    scan_id=scan_id,
                    file_id=file_id,
                    node_id=node.id,
                    scope_id=None,
                    source_text=node.node_type,
                    referenced_name=ref_name,
                    reference_kind=ref_kind,
                    start_line=node.start_line,
                    start_column=node.start_column,
                    end_line=node.end_line,
                    end_column=node.end_column,
                    metadata={"node_type": node.node_type},
                )
                references.append(raw_ref)

        return references
