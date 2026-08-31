"""CallSiteDetector — extracts invocation expressions and caller contexts from CST/AST nodes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.models.call_site import CallKind


@dataclass
class RawCallSite:
    source_node_id: str | None
    caller_name: str | None
    callee_name: str
    receiver_name: str | None
    call_kind: str
    is_async: bool
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    source_text: str = ""
    arguments: list[str] = field(default_factory=list)


class CallSiteDetector:
    """Detects call sites from normalized AST nodes and reference records."""

    CALL_NODE_TYPES = {
        "call", "call_expression", "method_invocation",
        "object_creation_expression", "new_expression",
        "await_expression", "decorator", "annotation"
    }

    def detect_call_sites(
        self,
        nodes: list[ASTNodeRecord],
        file_language: str,
        reference_map: dict[str, str] | None = None,
        symbol_loc_map: dict[tuple[str, int, int], str] | None = None,
    ) -> list[RawCallSite]:
        """Traverse AST nodes to identify all function and method calls."""
        call_sites: list[RawCallSite] = []
        node_map = {n.id: n for n in nodes}
        ref_map = reference_map or {}
        loc_map = symbol_loc_map or {}

        for node in nodes:
            # Detect call expressions
            if node.node_type in self.CALL_NODE_TYPES:
                # Find caller scope
                caller_name = self._find_enclosing_caller(node, node_map)
                
                # Determine callee name and receiver
                callee_name, receiver_name, call_kind, is_async = self._extract_call_details(
                    node, node_map, file_language, ref_map, loc_map
                )

                if callee_name:
                    call_sites.append(
                        RawCallSite(
                            source_node_id=node.id,
                            caller_name=caller_name,
                            callee_name=callee_name,
                            receiver_name=receiver_name,
                            call_kind=call_kind,
                            is_async=is_async,
                            start_line=node.start_line,
                            start_column=node.start_column,
                            end_line=node.end_line,
                            end_column=node.end_column,
                            source_text=callee_name,
                        )
                    )

        return call_sites

    def _find_enclosing_caller(
        self, node: ASTNodeRecord, node_map: dict[str, ASTNodeRecord]
    ) -> str:
        """Ascend parent chain to find the enclosing function/method or module."""
        curr = node.parent_id
        while curr and curr in node_map:
            p_node = node_map[curr]
            if p_node.node_type in (
                "function_definition", "method_declaration", "function_declaration", "constructor_declaration"
            ):
                return p_node.id
            curr = p_node.parent_id
        return "MODULE:global"

    def _extract_call_details(
        self,
        node: ASTNodeRecord,
        node_map: dict[str, ASTNodeRecord],
        language: str,
        ref_map: dict[str, str],
        loc_map: dict[tuple[str, int, int], str],
    ) -> tuple[str, str | None, str, bool]:
        """Extract callee identifier, receiver, call_kind, and is_async flag."""
        is_async = (node.node_type == "await_expression")
        call_kind = CallKind.FUNCTION_CALL.value

        if node.node_type in ("object_creation_expression", "new_expression"):
            call_kind = CallKind.CONSTRUCTOR_CALL.value

        callee_name = f"call_at_L{node.start_line + 1}"
        receiver_name = None

        children = [n for n in node_map.values() if n.parent_id == node.id]
        
        # 1. Identify the function child (field_name == 'function' or first child)
        fn_child = next((c for c in children if c.field_name == "function"), children[0] if children else None)
        if fn_child:
            loc_key = (fn_child.file_id, fn_child.start_line, fn_child.start_column)
            if loc_key in loc_map:
                callee_name = loc_map[loc_key]
            elif fn_child.id in ref_map:
                callee_name = ref_map[fn_child.id]
            elif fn_child.node_type not in ("identifier", "name", "property_identifier", "attribute", "member_expression", "field_access"):
                callee_name = fn_child.node_type

        # 2. Check for receiver and attribute access
        for child in children:
            if child.node_type in ("attribute", "member_expression", "field_access"):
                call_kind = CallKind.METHOD_CALL.value
                sub_children = [n for n in node_map.values() if n.parent_id == child.id]
                if len(sub_children) >= 2:
                    recv_child = sub_children[0]
                    callee_child = sub_children[-1]

                    recv_key = (recv_child.file_id, recv_child.start_line, recv_child.start_column)
                    callee_key = (callee_child.file_id, callee_child.start_line, callee_child.start_column)

                    receiver_name = loc_map.get(recv_key, ref_map.get(recv_child.id, recv_child.node_type))
                    callee_name = loc_map.get(callee_key, ref_map.get(callee_child.id, callee_child.node_type))

        return callee_name, receiver_name, call_kind, is_async
