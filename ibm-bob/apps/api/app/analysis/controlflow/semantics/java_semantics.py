"""Java, C#, Go, and C++ language control flow semantics implementation."""

from __future__ import annotations

from app.analysis.ast.normalization.normalizer import ASTNodeRecord
from app.analysis.controlflow.semantics.base_semantics import ControlFlowSemantics


class JavaSemantics(ControlFlowSemantics):
    """Java / C# / Go / C++ control flow constructs."""

    BRANCH_NODES = {
        "if_statement",
        "switch_statement",
        "ternary_expression",
        "switch_expression",
    }

    LOOP_NODES = {
        "while_statement",
        "for_statement",
        "enhanced_for_statement",
        "do_statement",
        "for_range_statement",
    }

    RETURN_NODES = {
        "return_statement",
    }

    THROW_NODES = {
        "throw_statement",
        "raise_statement",
    }

    BREAK_NODES = {
        "break_statement",
    }

    CONTINUE_NODES = {
        "continue_statement",
    }

    TRY_NODES = {
        "try_statement",
        "catch_clause",
        "finally_clause",
        "try_with_resources_statement",
    }

    ASYNC_NODES = {
        "await_expression",
    }

    GENERATOR_NODES = {
        "yield_expression",
    }

    def is_branch_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.BRANCH_NODES

    def is_loop_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.LOOP_NODES

    def is_return_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.RETURN_NODES

    def is_throw_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.THROW_NODES

    def is_break_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.BREAK_NODES

    def is_continue_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.CONTINUE_NODES

    def is_try_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.TRY_NODES

    def is_async_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.ASYNC_NODES

    def is_generator_node(self, node: ASTNodeRecord) -> bool:
        return node.node_type in self.GENERATOR_NODES
