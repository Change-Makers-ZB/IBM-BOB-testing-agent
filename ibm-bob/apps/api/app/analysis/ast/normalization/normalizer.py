"""
NormalizationEngine — transforms a ParseResult into normalized DB records.

Produces:
  - list[ASTNodeRecord]    (raw CST nodes with source locations)
  - list[RawEntity]        (semantic entities via EntityExtractor)
  - ASTMetricRecord        (aggregate metrics for this file)

All traversal is iterative (no recursion) to prevent stack overflow on deep trees.
"""

from __future__ import annotations

import hashlib
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

import structlog

from app.analysis.ast.normalization.entity_extractor import RawEntity, extract_entities
from app.analysis.ast.parser_core.parse_result import ParseResult

log = structlog.get_logger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Output dataclasses (mirror DB models without SQLAlchemy dependency)
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class ASTNodeRecord:
    """Normalized CST node ready for bulk DB insert."""
    id: str
    parser_run_id: str
    file_id: str
    language: str
    node_type: str
    named: bool
    field_name: str | None
    parent_id: str | None
    sibling_index: int
    depth: int
    start_byte: int
    end_byte: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    text_hash: str | None
    is_error: bool
    is_missing: bool


@dataclass
class ASTMetricRecord:
    """Aggregate metrics for a single parsed file."""
    parser_run_id: str
    file_id: str
    scan_id: str
    ast_node_count: int = 0
    named_node_count: int = 0
    error_node_count: int = 0
    max_depth: int = 0
    function_count: int = 0
    class_count: int = 0
    import_count: int = 0
    export_count: int = 0
    variable_count: int = 0
    comment_count: int = 0
    docstring_count: int = 0


@dataclass
class NormalizationResult:
    """Complete output from normalizing one file."""
    ast_nodes: list[ASTNodeRecord] = field(default_factory=list)
    entities: list[RawEntity] = field(default_factory=list)
    metric: ASTMetricRecord | None = None
    normalization_duration_ms: float = 0.0


# ─────────────────────────────────────────────────────────────────────────────
# Deterministic ID generation
# ─────────────────────────────────────────────────────────────────────────────

def _node_id(
    parser_run_id: str,
    file_id: str,
    node_type: str,
    start_byte: int,
    end_byte: int,
    sibling_index: int = 0,
    depth: int = 0,
) -> str:
    """Generate a deterministic UUID string for an AST node.

    Includes parser_run_id, depth, and sibling_index so that identical byte ranges
    or zero-width nodes do not collide in UNIQUE constraints.
    """
    raw = f"{parser_run_id}:{file_id}:{node_type}:{start_byte}:{end_byte}:{depth}:{sibling_index}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


def _text_hash(source: bytes, start_byte: int, end_byte: int) -> str | None:
    """Compute SHA-256 of node text bytes. Returns None for empty spans."""
    if end_byte <= start_byte:
        return None
    try:
        chunk = source[start_byte:end_byte]
        return hashlib.sha256(chunk).hexdigest()
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# NormalizationEngine
# ─────────────────────────────────────────────────────────────────────────────

class NormalizationEngine:
    """Transforms a ParseResult into normalized ASTNode records and ProgramEntities.

    Usage:
        engine = NormalizationEngine()
        result = engine.normalize(
            parse_result=result,
            parser_run_id="...",
            file_id="...",
            scan_id="...",
            relative_path="...",
            language="Python",
            store_raw_nodes=True,
        )
    """

    def normalize(
        self,
        *,
        parse_result: ParseResult,
        parser_run_id: str,
        file_id: str,
        scan_id: str,
        relative_path: str,
        language: str,
        store_raw_nodes: bool = True,
        max_node_count: int = 500_000,
    ) -> NormalizationResult:
        """Normalize a ParseResult into DB-ready records.

        Args:
            parse_result: Output from a LanguageParser.parse() call.
            parser_run_id: FK to the ParserRun row.
            file_id: FK to the FileRecord row.
            scan_id: FK to the Scan row.
            relative_path: Used by entity extractors for qualified names.
            language: Canonical language name.
            store_raw_nodes: If False, skips CST node extraction (saves DB space).
            max_node_count: Safety limit on total nodes stored.

        Returns:
            NormalizationResult with nodes, entities, and metrics.
        """
        t_start = time.perf_counter()
        output = NormalizationResult()

        if not parse_result.is_usable:
            output.metric = ASTMetricRecord(
                parser_run_id=parser_run_id,
                file_id=file_id,
                scan_id=scan_id,
            )
            return output

        # ── Raw CST node extraction ──────────────────────────────────────────
        if store_raw_nodes and hasattr(parse_result.raw_tree, "root_node"):
            output.ast_nodes = self._extract_nodes(
                tree=parse_result.raw_tree,
                parser_run_id=parser_run_id,
                file_id=file_id,
                language=language,
                source=parse_result.source_bytes,
                max_node_count=max_node_count,
            )
            parse_result.node_count = len(output.ast_nodes)
            parse_result.named_node_count = sum(1 for n in output.ast_nodes if n.named)
            parse_result.error_node_count = sum(1 for n in output.ast_nodes if n.is_error)

        # ── Entity extraction ────────────────────────────────────────────────
        output.entities = extract_entities(
            parse_result=parse_result,
            file_id=file_id,
            relative_path=relative_path,
            language=language,
        )

        # ── Metric assembly ──────────────────────────────────────────────────
        output.metric = self._build_metric(
            parser_run_id=parser_run_id,
            file_id=file_id,
            scan_id=scan_id,
            nodes=output.ast_nodes,
            entities=output.entities,
        )

        output.normalization_duration_ms = (time.perf_counter() - t_start) * 1000
        parse_result.normalization_duration_ms = output.normalization_duration_ms

        log.debug(
            "normalization_complete",
            file_id=file_id,
            language=language,
            node_count=len(output.ast_nodes),
            entity_count=len(output.entities),
            duration_ms=round(output.normalization_duration_ms, 2),
        )

        return output

    # ─────────────────────────────────────────────────────────────────────
    # Iterative CST node traversal
    # ─────────────────────────────────────────────────────────────────────

    def _extract_nodes(
        self,
        *,
        tree: Any,
        parser_run_id: str,
        file_id: str,
        language: str,
        source: bytes,
        max_node_count: int,
    ) -> list[ASTNodeRecord]:
        """Walk the tree iteratively in DFS pre-order, producing ASTNodeRecords.

        Stack items: (node, depth, parent_id, sibling_index, field_name)
        """
        records: list[ASTNodeRecord] = []
        # Stack: (node, depth, parent_id, sibling_index, field_name)
        stack: list[tuple[Any, int, str | None, int, str | None]] = [
            (tree.root_node, 0, None, 0, None)
        ]

        while stack:
            if len(records) >= max_node_count:
                log.warning(
                    "ast_node_count_limit_reached",
                    file_id=file_id,
                    limit=max_node_count,
                )
                break

            node, depth, parent_id, sibling_index, field_name = stack.pop()

            node_id = _node_id(
                parser_run_id, file_id, node.type, node.start_byte, node.end_byte, sibling_index, depth
            )
            text_hash = _text_hash(source, node.start_byte, node.end_byte)

            records.append(ASTNodeRecord(
                id=node_id,
                parser_run_id=parser_run_id,
                file_id=file_id,
                language=language,
                node_type=node.type,
                named=node.is_named,
                field_name=field_name,
                parent_id=parent_id,
                sibling_index=sibling_index,
                depth=depth,
                start_byte=node.start_byte,
                end_byte=node.end_byte,
                start_line=node.start_point[0],
                start_column=node.start_point[1],
                end_line=node.end_point[0],
                end_column=node.end_point[1],
                text_hash=text_hash,
                is_error=node.type == "ERROR",
                is_missing=node.is_missing,
            ))

            # Push children in REVERSE order so left-to-right processing when popped
            children = node.children
            for i, child in enumerate(reversed(children)):
                idx = len(children) - 1 - i
                # Determine field name for this child
                child_field = node.field_name_for_child(idx) if hasattr(node, "field_name_for_child") else None
                stack.append((child, depth + 1, node_id, idx, child_field))

        return records

    # ─────────────────────────────────────────────────────────────────────
    # Metric computation
    # ─────────────────────────────────────────────────────────────────────

    def _build_metric(
        self,
        *,
        parser_run_id: str,
        file_id: str,
        scan_id: str,
        nodes: list[ASTNodeRecord],
        entities: list[RawEntity],
    ) -> ASTMetricRecord:
        max_depth = max((n.depth for n in nodes), default=0)
        error_count = sum(1 for n in nodes if n.is_error)

        # Count by entity type
        entity_counts: dict[str, int] = {}
        for e in entities:
            entity_counts[e.entity_type] = entity_counts.get(e.entity_type, 0) + 1

        return ASTMetricRecord(
            parser_run_id=parser_run_id,
            file_id=file_id,
            scan_id=scan_id,
            ast_node_count=len(nodes),
            named_node_count=sum(1 for n in nodes if n.named),
            error_node_count=error_count,
            max_depth=max_depth,
            function_count=entity_counts.get("function", 0) + entity_counts.get("method", 0),
            class_count=entity_counts.get("class", 0) + entity_counts.get("struct", 0),
            import_count=entity_counts.get("import", 0),
            export_count=entity_counts.get("export", 0),
            variable_count=entity_counts.get("variable", 0),
            comment_count=entity_counts.get("comment", 0),
            docstring_count=entity_counts.get("docstring", 0),
        )
