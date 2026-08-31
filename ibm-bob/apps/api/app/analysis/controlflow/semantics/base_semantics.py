"""Abstract base class for language-specific Control Flow Semantics."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.analysis.ast.normalization.normalizer import ASTNodeRecord


class ControlFlowSemantics(ABC):
    """Abstract interface defining language-specific CFG node classifications and control transfer rules."""

    @abstractmethod
    def is_branch_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node represents a conditional branching construct (if, switch, ternary)."""
        pass

    @abstractmethod
    def is_loop_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node represents a loop header (while, for, do-while)."""
        pass

    @abstractmethod
    def is_return_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is a return / exit statement."""
        pass

    @abstractmethod
    def is_throw_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is a throw / raise / panic statement."""
        pass

    @abstractmethod
    def is_break_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is a break statement."""
        pass

    @abstractmethod
    def is_continue_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is a continue statement."""
        pass

    @abstractmethod
    def is_try_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is a try statement / exception handler block."""
        pass

    @abstractmethod
    def is_async_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is an async function or await expression."""
        pass

    @abstractmethod
    def is_generator_node(self, node: ASTNodeRecord) -> bool:
        """Return True if node is a yield / yield from expression."""
        pass
