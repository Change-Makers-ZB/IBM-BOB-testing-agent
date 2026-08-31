"""
Query Understanding Engine for Phase 9 ACRE.

Parses raw user prompts, classifies reasoning mode & intent, identifies scope,
and extracts target code entities.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from app.models.ai_reasoning import ReasoningMode


@dataclass
class QueryUnderstanding:
    """Parsed representation of user query intent and target scope."""

    query: str
    mode: str = ReasoningMode.EXPLAIN.value
    scope: str = "repository"
    target_entities: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    constraints: dict[str, Any] = field(default_factory=dict)
    ambiguities: list[str] = field(default_factory=list)


class QueryUnderstandingEngine:
    """Analyzes and structures user natural language queries."""

    def analyze(self, query: str, default_scope: str = "repository") -> QueryUnderstanding:
        q_lower = query.lower().strip()
        mode = ReasoningMode.EXPLAIN.value

        # Intent Classification
        if any(w in q_lower for w in ["unreachable", "subsumed", "logic", "contradict", "bug", "defect"]):
            mode = ReasoningMode.LOGIC.value
        elif any(re.search(r'\b' + re.escape(w) + r'\b', q_lower) for w in ["trace", "reach", "flow from", "data path", "call path"]):
            mode = ReasoningMode.TRACE.value
        elif any(w in q_lower for w in ["impact", "break", "if i change", "affect", "dependent"]):
            mode = ReasoningMode.IMPACT.value
        elif any(w in q_lower for w in ["architecture", "overview", "component", "structure", "layers"]):
            mode = ReasoningMode.ARCHITECTURE.value
        elif any(w in q_lower for w in ["risk", "security", "vulnerability", "null", "leak"]):
            mode = ReasoningMode.RISK.value
        elif any(w in q_lower for w in ["investigate", "why did", "explain finding", "finding"]):
            mode = ReasoningMode.INVESTIGATE.value
        elif any(w in q_lower for w in ["compare", "diff", "change between"]):
            mode = ReasoningMode.COMPARE.value
        elif any(w in q_lower for w in ["summarize", "brief"]):
            mode = ReasoningMode.SUMMARIZE.value

        # Scope Detection
        scope = default_scope
        if "file" in q_lower:
            scope = "file"
        elif "function" in q_lower or "method" in q_lower:
            scope = "function"
        elif "class" in q_lower:
            scope = "class"
        elif "module" in q_lower:
            scope = "module"

        # Entity Extraction (camelCase, snake_case, identifiers, quotes)
        target_entities = re.findall(r'`([^`]+)`|"([^"]+)"|\b([a-zA-Z_][a-zA-Z0-9_]{2,})\b', query)
        flat_entities: list[str] = []
        for match in target_entities:
            val = next((m for m in match if m), "").strip()
            if val and len(val) >= 3 and val.lower() not in {"what", "how", "does", "this", "from", "with", "that", "there", "the", "and", "file", "function"}:
                flat_entities.append(val)

        # Deduplicate preserving order
        unique_entities = list(dict.fromkeys(flat_entities))

        return QueryUnderstanding(
            query=query,
            mode=mode,
            scope=scope,
            target_entities=unique_entities,
            keywords=query.split(),
        )
