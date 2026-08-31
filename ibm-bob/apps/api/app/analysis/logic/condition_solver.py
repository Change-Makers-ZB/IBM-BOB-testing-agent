"""
Phase 8: Condition Solver & Language Truthiness Reasoning Foundation.

Provides deterministic expression normalization, simplification, truthiness checking,
and satisfiability solving (e.g., detecting impossible x > 10 AND x < 5 conditions).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class TruthinessKind(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CSHARP = "csharp"
    GO = "go"
    CPP = "cpp"
    DART = "dart"


class LanguageTruthinessModel:
    """Provides language-specific truthiness evaluation rules."""

    @staticmethod
    def is_falsy_literal(val_str: str, language: str = "python") -> bool:
        val = val_str.strip()
        lang = language.lower()

        if lang in ("python",):
            return val in ("False", "0", "0.0", "None", "''", '""', "[]", "{}", "set()", "()")
        elif lang in ("javascript", "typescript"):
            return val in ("false", "0", "-0", "0n", "''", '""', "null", "undefined", "NaN")
        elif lang in ("java", "csharp", "cpp", "go", "dart"):
            return val in ("false", "0", "NULL", "nullptr", "nil", "null")
        return val in ("false", "0", "None", "null")

    @staticmethod
    def is_truthy_literal(val_str: str, language: str = "python") -> bool:
        val = val_str.strip()
        lang = language.lower()

        if lang in ("python",):
            return val in ("True", "1", "1.0")
        elif lang in ("javascript", "typescript"):
            return val in ("true", "1")
        elif lang in ("java", "csharp", "cpp", "go", "dart"):
            return val in ("true", "1")
        return val in ("true", "1", "True")


@dataclass
class NormalizedAtomicCondition:
    variable: str
    operator: str  # '=', '!=', '>', '>=', '<', '<=', 'IN', 'IS_NULL', 'IS_NOT_NULL', 'TYPE_CHECK'
    value: Any
    raw_text: str

    def key(self) -> str:
        return f"{self.variable} {self.operator} {self.value}"


class ConditionSolver:
    """Bounded deterministic logic solver for condition satisfiability & contradiction analysis."""

    @classmethod
    def normalize_expression(cls, expr: str, language: str = "python") -> str:
        """Normalize logically equivalent condition expressions."""
        if not expr:
            return ""
        cleaned = expr.strip()

        # Simplify double negation: NOT(NOT(x)) -> x
        cleaned = re.sub(r'^\s*(?:not|!)\s*\(\s*(?:not|!)\s*\(\s*(.*?)\s*\)\s*\)\s*$', r'\1', cleaned, flags=re.IGNORECASE)

        # Normalize 10 < x to x > 10
        m = re.match(r'^(\d+(?:\.\d+)?)\s*<\s*([a-zA-Z_][a-zA-Z0-9_.]*)$', cleaned)
        if m:
            return f"{m.group(2)} > {m.group(1)}"

        m = re.match(r'^(\d+(?:\.\d+)?)\s*<=\s*([a-zA-Z_][a-zA-Z0-9_.]*)$', cleaned)
        if m:
            return f"{m.group(2)} >= {m.group(1)}"

        m = re.match(r'^(\d+(?:\.\d+)?)\s*>\s*([a-zA-Z_][a-zA-Z0-9_.]*)$', cleaned)
        if m:
            return f"{m.group(2)} < {m.group(1)}"

        m = re.match(r'^(\d+(?:\.\d+)?)\s*>=\s*([a-zA-Z_][a-zA-Z0-9_.]*)$', cleaned)
        if m:
            return f"{m.group(2)} <= {m.group(1)}"

        # Normalize is None / is not None / === null / !== null
        if language.lower() in ("python",):
            cleaned = re.sub(r'\b([a-zA-Z_][a-zA-Z0-9_.]*)\s+is\s+None\b', r'\1 == None', cleaned)
            cleaned = re.sub(r'\b([a-zA-Z_][a-zA-Z0-9_.]*)\s+is\s+not\s+None\b', r'\1 != None', cleaned)

        return cleaned

    @classmethod
    def parse_atomic_condition(cls, expr: str) -> Optional[NormalizedAtomicCondition]:
        """Parse a simple binary expression into a NormalizedAtomicCondition."""
        norm = cls.normalize_expression(expr)

        # Null check
        m = re.match(r'^([a-zA-Z_][a-zA-Z0-9_.]*)\s*(?:==|is)\s*(?:None|null|nil|undefined)$', norm, re.IGNORECASE)
        if m:
            return NormalizedAtomicCondition(m.group(1), "IS_NULL", None, norm)

        m = re.match(r'^([a-zA-Z_][a-zA-Z0-9_.]*)\s*(?:!=|is\s+not)\s*(?:None|null|nil|undefined)$', norm, re.IGNORECASE)
        if m:
            return NormalizedAtomicCondition(m.group(1), "IS_NOT_NULL", None, norm)

        # Comparison operators
        m = re.match(r'^([a-zA-Z_][a-zA-Z0-9_.]*)\s*(==|===|!=|!==|>=|<=|>|<)\s*(-?\d+(?:\.\d+)?|[a-zA-Z_][a-zA-Z0-9_.]*|"[^"]*"|\'[^\']*\')', norm)
        if m:
            var, op, val_str = m.group(1), m.group(2), m.group(3)
            # Normalize op
            if op in ("==", "==="):
                op = "="
            elif op in ("!=", "!=="):
                op = "!="
            
            # Cast numeric if possible
            val: Any = val_str
            try:
                if "." in val_str:
                    val = float(val_str)
                else:
                    val = int(val_str)
            except ValueError:
                val = val_str.strip('"\'')

            return NormalizedAtomicCondition(var, op, val, norm)

        return None

    @classmethod
    def is_contradictory_pair(cls, cond1: NormalizedAtomicCondition, cond2: NormalizedAtomicCondition) -> Tuple[bool, str]:
        """Check if two atomic conditions on the same variable are contradictory."""
        if cond1.variable != cond2.variable:
            return False, ""

        v = cond1.variable

        # x == null AND x != null
        if (cond1.operator == "IS_NULL" and cond2.operator == "IS_NOT_NULL") or \
           (cond1.operator == "IS_NOT_NULL" and cond2.operator == "IS_NULL"):
            return True, f"Variable '{v}' cannot be both null and non-null simultaneously."

        # x = A AND x = B (where A != B)
        if cond1.operator == "=" and cond2.operator == "=" and cond1.value != cond2.value:
            return True, f"Variable '{v}' cannot equal both '{cond1.value}' and '{cond2.value}'."

        # x = A AND x != A
        if (cond1.operator == "=" and cond2.operator == "!=" and cond1.value == cond2.value) or \
           (cond1.operator == "!=" and cond2.operator == "=" and cond1.value == cond2.value):
            return True, f"Variable '{v}' cannot equal '{cond1.value}' while also being unequal to '{cond1.value}'."

        # Numeric range bounds contradiction: x > 10 AND x < 5
        if isinstance(cond1.value, (int, float)) and isinstance(cond2.value, (int, float)):
            val1, val2 = cond1.value, cond2.value

            # x > 10 AND x < 5
            if (cond1.operator in (">", ">=") and cond2.operator in ("<", "<=")) and val1 > val2:
                return True, f"No value for '{v}' can satisfy both '{v} {cond1.operator} {val1}' and '{v} {cond2.operator} {val2}'."

            if (cond2.operator in (">", ">=") and cond1.operator in ("<", "<=")) and val2 > val1:
                return True, f"No value for '{v}' can satisfy both '{v} {cond2.operator} {val2}' and '{v} {cond1.operator} {val1}'."

            # x > 10 AND x == 5
            if cond1.operator in (">", ">=") and cond2.operator == "=" and val2 < val1:
                return True, f"Variable '{v}' cannot equal {val2} while constrained by '{v} {cond1.operator} {val1}'."

            if cond2.operator in (">", ">=") and cond1.operator == "=" and val1 < val2:
                return True, f"Variable '{v}' cannot equal {val1} while constrained by '{v} {cond2.operator} {val2}'."

        return False, ""

    @classmethod
    def is_subsumed(cls, parent_cond: NormalizedAtomicCondition, child_cond: NormalizedAtomicCondition) -> Tuple[bool, str]:
        """Check if child_cond is completely subsumed (implied) or rendered unreachable by parent_cond in branch ordering.
        
        Example: if x > 0: ... elif x > 10: ...
        The second branch x > 10 is subsumed because all x > 10 already entered x > 0!
        """
        if parent_cond.variable != child_cond.variable:
            return False, ""

        v = parent_cond.variable

        # parent: x > 0, child: x > 10 (both > or >=)
        if isinstance(parent_cond.value, (int, float)) and isinstance(child_cond.value, (int, float)):
            p_op, c_op = parent_cond.operator, child_cond.operator
            p_val, c_val = parent_cond.value, child_cond.value

            if p_op in (">", ">=") and c_op in (">", ">="):
                if p_val <= c_val:
                    return True, f"Preceding branch '{v} {p_op} {p_val}' includes all cases where '{v} {c_op} {c_val}'."

            if p_op in ("<", "<=") and c_op in ("<", "<="):
                if p_val >= c_val:
                    return True, f"Preceding branch '{v} {p_op} {p_val}' includes all cases where '{v} {c_op} {c_val}'."

        return False, ""
