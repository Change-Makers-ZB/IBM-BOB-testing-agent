"""ScopeBuilder — builds lexical scope trees from AST/CST nodes for a file."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field
from typing import Any

from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.models.scope import ScopeType


def det_scope_id(scan_id: str, file_id: str, scope_type: str, start_line: int, start_col: int) -> str:
    """Generate a deterministic UUID string for a Scope."""
    raw = f"{scan_id}:{file_id}:{scope_type}:{start_line}:{start_col}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


@dataclass
class RawScope:
    """Dataclass representing a scope before DB persistence."""
    id: str
    scan_id: str
    file_id: str
    parent_scope_id: str | None
    scope_type: str
    owner_symbol_id: str | None
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    depth: int
    metadata: dict = field(default_factory=dict)


class ScopeBuilder:
    """Constructs a tree of RawScopes for a parsed file."""

    SCOPE_NODE_TYPES = {
        "function_definition": ScopeType.FUNCTION.value,
        "function_declaration": ScopeType.FUNCTION.value,
        "method_declaration": ScopeType.METHOD.value,
        "method_definition": ScopeType.METHOD.value,
        "class_definition": ScopeType.CLASS.value,
        "class_declaration": ScopeType.CLASS.value,
        "interface_declaration": ScopeType.CLASS.value,
        "struct_specifier": ScopeType.CLASS.value,
        "namespace_definition": ScopeType.NAMESPACE.value,
        "namespace_declaration": ScopeType.NAMESPACE.value,
        "block": ScopeType.BLOCK.value,
        "statement_block": ScopeType.BLOCK.value,
        "compound_statement": ScopeType.BLOCK.value,
        "for_statement": ScopeType.LOOP.value,
        "while_statement": ScopeType.LOOP.value,
        "arrow_function": ScopeType.LAMBDA.value,
        "lambda_expression": ScopeType.LAMBDA.value,
    }

    def build_file_scopes(
        self,
        *,
        scan_id: str,
        file_id: str,
        ast_nodes: list[ASTNodeRecord],
    ) -> list[RawScope]:
        """Build scope tree for a file starting with GLOBAL/MODULE scope."""
        scopes: list[RawScope] = []

        global_id = det_scope_id(scan_id, file_id, ScopeType.GLOBAL.value, 0, 0)
        global_scope = RawScope(
            id=global_id,
            scan_id=scan_id,
            file_id=file_id,
            parent_scope_id=None,
            scope_type=ScopeType.GLOBAL.value,
            owner_symbol_id=None,
            start_line=0,
            start_column=0,
            end_line=999999,
            end_column=999,
            depth=0,
        )
        scopes.append(global_scope)

        if not ast_nodes:
            return scopes

        # Map node_id -> parent_scope_id
        node_scope_map: dict[str, str] = {}
        root_node = ast_nodes[0]
        node_scope_map[root_node.id] = global_id

        for node in ast_nodes:
            parent_scope_id = node_scope_map.get(node.parent_id or "", global_id)

            scope_type_val = self.SCOPE_NODE_TYPES.get(node.node_type)
            if scope_type_val:
                s_id = det_scope_id(scan_id, file_id, scope_type_val, node.start_line, node.start_column)
                raw_s = RawScope(
                    id=s_id,
                    scan_id=scan_id,
                    file_id=file_id,
                    parent_scope_id=parent_scope_id,
                    scope_type=scope_type_val,
                    owner_symbol_id=None,
                    start_line=node.start_line,
                    start_column=node.start_column,
                    end_line=node.end_line,
                    end_column=node.end_column,
                    depth=node.depth,
                    metadata={"node_type": node.node_type},
                )
                scopes.append(raw_s)
                node_scope_map[node.id] = s_id
            else:
                node_scope_map[node.id] = parent_scope_id

        return scopes
