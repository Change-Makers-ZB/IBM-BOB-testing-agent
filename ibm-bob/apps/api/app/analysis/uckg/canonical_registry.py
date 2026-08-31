"""
Canonical Identity Registry for Unified Code Knowledge Graph.

Ensures deterministic, scan-scoped node identity resolution to prevent duplicate
nodes across analysis phases (e.g., matching Phase 2 AST Entities with Phase 3 Symbols).
"""

from __future__ import annotations

import hashlib
import uuid
from typing import Dict, Optional

from app.analysis.uckg.node_types import KnowledgeGraphNodeType


def generate_canonical_key(
    node_type: str,
    qualified_name: str,
    file_path: str = "",
    start_line: Optional[int] = None,
) -> str:
    """Generate a deterministic semantic canonical key for a graph node."""
    norm_type = node_type.upper()
    norm_qname = qualified_name.strip()
    norm_file = file_path.strip().replace("\\", "/").lower()

    if norm_type in ("REPOSITORY", "PROJECT"):
        return f"{norm_type}::{norm_qname}"

    if norm_type in ("FILE", "DIRECTORY"):
        return f"{norm_type}::{norm_file}"

    if start_line is not None and start_line > 0 and norm_type in ("BASIC_BLOCK", "DEFINITION", "USE", "CALL_SITE"):
        return f"{norm_type}::{norm_file}::{norm_qname}::{start_line}"

    if norm_file:
        return f"{norm_type}::{norm_file}::{norm_qname}"

    return f"{norm_type}::{norm_qname}"


def generate_deterministic_node_id(scan_id: str, canonical_key: str) -> str:
    """Generate a deterministic UUID v5 from scan_id and canonical_key."""
    namespace = uuid.UUID(scan_id)
    return str(uuid.uuid5(namespace, canonical_key))


def generate_deterministic_edge_id(scan_id: str, source_node_id: str, target_node_id: str, edge_type: str) -> str:
    """Generate a deterministic UUID v5 for an edge from scan_id and edge components."""
    namespace = uuid.UUID(scan_id)
    raw_key = f"{source_node_id}::{edge_type.upper()}::{target_node_id}"
    return str(uuid.uuid5(namespace, raw_key))


class CanonicalIdentityRegistry:
    """Scan-scoped registry for canonical node mapping and deduplication."""

    def __init__(self, scan_id: str) -> None:
        self.scan_id = scan_id
        # Map: canonical_key -> node_id
        self._key_to_node_id: Dict[str, str] = {}
        # Map: entity_ref (e.g. symbol_id or entity_id) -> node_id
        self._entity_ref_to_node_id: Dict[str, str] = {}

    def get_or_create_node_id(
        self,
        canonical_key: str,
        entity_ref: Optional[str] = None,
    ) -> tuple[str, bool]:
        """Return (node_id, is_new)."""
        if canonical_key in self._key_to_node_id:
            node_id = self._key_to_node_id[canonical_key]
            if entity_ref:
                self._entity_ref_to_node_id[entity_ref] = node_id
            return node_id, False

        if entity_ref and entity_ref in self._entity_ref_to_node_id:
            node_id = self._entity_ref_to_node_id[entity_ref]
            self._key_to_node_id[canonical_key] = node_id
            return node_id, False

        node_id = generate_deterministic_node_id(self.scan_id, canonical_key)
        self._key_to_node_id[canonical_key] = node_id
        if entity_ref:
            self._entity_ref_to_node_id[entity_ref] = node_id
        return node_id, True

    def get_node_id_by_key(self, canonical_key: str) -> Optional[str]:
        return self._key_to_node_id.get(canonical_key)

    def get_node_id_by_ref(self, entity_ref: str) -> Optional[str]:
        return self._entity_ref_to_node_id.get(entity_ref)

    def register_alias(self, canonical_key: str, node_id: str) -> None:
        self._key_to_node_id[canonical_key] = node_id
