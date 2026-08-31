"""
EntityExtractor — extracts ProgramEntity records from a tree-sitter parse tree.

Each language has its own set of node types to visit and entity extraction logic.
This module uses a dispatch pattern: one method per language, delegating to
language-specific visitors.

IMPORTANT: Source code is never executed. Tree-sitter nodes are read-only.
"""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field
from typing import Any

import structlog

from app.analysis.ast.normalization.qualified_names import (
    build_cpp_qname,
    build_csharp_qname,
    build_generic_qname,
    build_go_qname,
    build_java_qname,
    build_javascript_qname,
    build_python_qname,
    build_typescript_qname,
)
from app.analysis.ast.parser_core.parse_result import ParseResult

log = structlog.get_logger(__name__)


@dataclass
class RawEntity:
    """A raw entity extracted from the AST before persistence."""

    entity_type: str
    name: str
    qualified_name: str
    start_byte: int
    end_byte: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    parent_qualified_name: str | None = None
    metadata: dict = field(default_factory=dict)


def _det_uuid(file_id: str, entity_type: str, qname: str, start_line: int) -> str:
    """Compute a deterministic UUID string from entity identity fields."""
    raw = f"{file_id}:{entity_type}:{qname}:{start_line}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


def extract_entities(
    parse_result: ParseResult,
    file_id: str,
    relative_path: str,
    language: str,
) -> list[RawEntity]:
    """Extract ProgramEntity records from a parsed tree.

    Dispatches to the correct language-specific extractor.
    Always returns a list (possibly empty). Never raises.
    """
    if not parse_result.is_usable:
        return []

    try:
        language_lower = language.lower()
        if language_lower == "python":
            return _extract_python(parse_result, file_id, relative_path)
        elif language_lower in ("javascript",):
            return _extract_javascript(parse_result, file_id, relative_path)
        elif language_lower == "typescript":
            return _extract_typescript(parse_result, file_id, relative_path)
        elif language_lower == "java":
            return _extract_java(parse_result, file_id, relative_path)
        elif language_lower == "c#":
            return _extract_csharp(parse_result, file_id, relative_path)
        elif language_lower == "go":
            return _extract_go(parse_result, file_id, relative_path)
        elif language_lower == "c++":
            return _extract_cpp(parse_result, file_id, relative_path)
        else:
            # Generic extractor for Level 2 languages
            return _extract_generic_structural(parse_result, file_id, relative_path, language)
    except Exception as exc:
        log.error(
            "entity_extraction_failed",
            file_id=file_id,
            language=language,
            error=str(exc),
            exc_info=True,
        )
        return []


# ─────────────────────────────────────────────────────────────────────────────
# Shared helpers
# ─────────────────────────────────────────────────────────────────────────────

def _node_text(node: Any, source: bytes) -> str:
    """Safely extract text from a tree-sitter node."""
    try:
        return source[node.start_byte:node.end_byte].decode("utf-8", errors="replace")
    except Exception:
        return ""


def _child_by_field(node: Any, field_name: str) -> Any | None:
    """Return the first child of a node with the given field name."""
    return node.child_by_field_name(field_name)


def _named_child_text(node: Any, field_name: str, source: bytes) -> str | None:
    """Return text of a named child, or None if not found."""
    child = _child_by_field(node, field_name)
    if child is None:
        return None
    return _node_text(child, source)


# ─────────────────────────────────────────────────────────────────────────────
# Python extractor
# ─────────────────────────────────────────────────────────────────────────────

def _extract_python(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract Python entities: functions, classes, imports, decorators, variables."""
    entities: list[RawEntity] = []
    source = result.source_bytes

    # Iterative DFS with class chain tracking
    # Stack items: (node, class_chain, parent_qname)
    stack = [(result.raw_tree.root_node, [], None)]

    while stack:
        node, class_chain, parent_qname = stack.pop()

        if node.type == "function_definition":
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = "method" if class_chain else "function"
                qname = build_python_qname(
                    file_relative_path=relative_path,
                    class_chain=class_chain,
                    name=name,
                )
                is_async = any(c.type == "async" for c in node.parent.children if node.parent) \
                    or (node.prev_sibling and node.prev_sibling.type == "async")
                # Check for async
                async_flag = False
                p = node.parent
                if p and p.type == "decorated_definition":
                    p2 = p.parent
                    if p2:
                        for c in p2.children:
                            if c.type == "async":
                                async_flag = True

                # simpler async detection via preceding sibling at module level
                prev = node.prev_sibling
                while prev and prev.type in ("comment",):
                    prev = prev.prev_sibling
                if prev and prev.type == "async":
                    async_flag = True

                params = _child_by_field(node, "parameters")
                param_names = []
                if params:
                    for ch in params.children:
                        if ch.type in ("identifier", "typed_parameter", "default_parameter"):
                            pname = _node_text(ch, source).split(":")[0].split("=")[0].strip()
                            if pname and pname not in ("(", ")", ",", "self", "cls"):
                                param_names.append(pname)

                return_type = _named_child_text(node, "return_type", source)

                entities.append(RawEntity(
                    entity_type=entity_type,
                    name=name,
                    qualified_name=qname,
                    start_byte=node.start_byte,
                    end_byte=node.end_byte,
                    start_line=node.start_point[0],
                    start_column=node.start_point[1],
                    end_line=node.end_point[0],
                    end_column=node.end_point[1],
                    parent_qualified_name=parent_qname,
                    metadata={
                        "is_async": async_flag,
                        "parameters": param_names,
                        "return_type": return_type,
                    },
                ))
                # Walk into function body with same class chain
                for child in reversed(node.children):
                    stack.append((child, class_chain, qname))
                continue

        elif node.type == "class_definition":
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_python_qname(
                    file_relative_path=relative_path,
                    class_chain=class_chain,
                    name=name,
                )
                # Superclasses
                bases = []
                args = _child_by_field(node, "argument_list") or _child_by_field(node, "superclasses")
                if args:
                    for ch in args.children:
                        if ch.type == "identifier":
                            bases.append(_node_text(ch, source))

                entities.append(RawEntity(
                    entity_type="class",
                    name=name,
                    qualified_name=qname,
                    start_byte=node.start_byte,
                    end_byte=node.end_byte,
                    start_line=node.start_point[0],
                    start_column=node.start_point[1],
                    end_line=node.end_point[0],
                    end_column=node.end_point[1],
                    parent_qualified_name=parent_qname,
                    metadata={"superclasses": bases},
                ))
                new_chain = class_chain + [name]
                for child in reversed(node.children):
                    stack.append((child, new_chain, qname))
                continue

        elif node.type in ("import_statement", "import_from_statement"):
            # Extract all imported names
            for child in node.children:
                if child.type in ("dotted_name", "aliased_import"):
                    name = _node_text(child, source)
                    qname = build_python_qname(
                        file_relative_path=relative_path,
                        class_chain=[],
                        name=f"import:{name}",
                    )
                    entities.append(RawEntity(
                        entity_type="import",
                        name=name,
                        qualified_name=qname,
                        start_byte=node.start_byte,
                        end_byte=node.end_byte,
                        start_line=node.start_point[0],
                        start_column=node.start_point[1],
                        end_line=node.end_point[0],
                        end_column=node.end_point[1],
                        parent_qualified_name=parent_qname,
                        metadata={"statement": _node_text(node, source)},
                    ))
                    break  # one entity per import statement

        elif node.type == "decorated_definition":
            # Let the inner node be processed (function or class)
            for child in reversed(node.children):
                stack.append((child, class_chain, parent_qname))
            continue

        elif node.type == "comment":
            # Capture module-level and class-level comments/docstrings
            text = _node_text(node, source)
            if text.startswith("#"):
                qname = build_python_qname(
                    file_relative_path=relative_path,
                    class_chain=class_chain,
                    name=f"comment:L{node.start_point[0]+1}",
                )
                entities.append(RawEntity(
                    entity_type="comment",
                    name=f"# comment at line {node.start_point[0]+1}",
                    qualified_name=qname,
                    start_byte=node.start_byte,
                    end_byte=node.end_byte,
                    start_line=node.start_point[0],
                    start_column=node.start_point[1],
                    end_line=node.end_point[0],
                    end_column=node.end_point[1],
                    parent_qualified_name=parent_qname,
                    metadata={},
                ))
            continue

        # Push children
        for child in reversed(node.children):
            stack.append((child, class_chain, parent_qname))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# JavaScript extractor
# ─────────────────────────────────────────────────────────────────────────────

def _extract_javascript(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract JavaScript entities: functions, classes, imports, exports."""
    entities: list[RawEntity] = []
    source = result.source_bytes
    stack = [(result.raw_tree.root_node, [], None)]

    while stack:
        node, class_chain, parent_qname = stack.pop()

        if node.type in ("function_declaration", "function"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = "method" if class_chain else "function"
                qname = build_javascript_qname(class_chain=class_chain, name=name)
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname,
                    metadata={"is_async": _node_text(node, source).startswith("async")},
                ))
                for child in reversed(node.children):
                    stack.append((child, class_chain, qname))
                continue

        elif node.type in ("arrow_function",):
            # Arrow functions assigned to variables
            pass  # parent variable_declarator handles this

        elif node.type == "class_declaration":
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_javascript_qname(class_chain=class_chain, name=name)
                heritage = _child_by_field(node, "class_heritage")
                superclass = _node_text(heritage, source) if heritage else None
                entities.append(RawEntity(
                    entity_type="class", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname,
                    metadata={"superclass": superclass},
                ))
                for child in reversed(node.children):
                    stack.append((child, class_chain + [name], qname))
                continue

        elif node.type == "import_statement":
            name = _node_text(node, source)[:200]
            qname = build_javascript_qname(class_chain=[], name=f"import:L{node.start_point[0]+1}")
            entities.append(RawEntity(
                entity_type="import", name=name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))

        elif node.type == "export_statement":
            name = _node_text(node, source)[:200]
            qname = build_javascript_qname(class_chain=[], name=f"export:L{node.start_point[0]+1}")
            entities.append(RawEntity(
                entity_type="export", name=name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))

        for child in reversed(node.children):
            stack.append((child, class_chain, parent_qname))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# TypeScript extractor (extends JS with interfaces/types/enums)
# ─────────────────────────────────────────────────────────────────────────────

def _extract_typescript(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract TypeScript entities — extends JS extraction with TS-specific nodes."""
    # Start with JS extraction then add TS-specific types
    entities = _extract_javascript_base_ts(result, file_id, relative_path)
    return entities


def _extract_javascript_base_ts(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Shared JS/TS extraction (handles both tree grammars)."""
    entities: list[RawEntity] = []
    source = result.source_bytes
    ns_chain: list[str] = []
    stack = [(result.raw_tree.root_node, [], [], None)]  # node, ns_chain, class_chain, parent_qname

    while stack:
        node, ns_chain, class_chain, parent_qname = stack.pop()

        if node.type in ("function_declaration", "function", "method_definition"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = "method" if class_chain else "function"
                qname = build_typescript_qname(
                    namespace_chain=ns_chain, class_chain=class_chain, name=name
                )
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))
                for child in reversed(node.children):
                    stack.append((child, ns_chain, class_chain, qname))
                continue

        elif node.type in ("class_declaration",):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_typescript_qname(namespace_chain=ns_chain, class_chain=class_chain, name=name)
                entities.append(RawEntity(
                    entity_type="class", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))
                for child in reversed(node.children):
                    stack.append((child, ns_chain, class_chain + [name], qname))
                continue

        elif node.type in ("interface_declaration",):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_typescript_qname(namespace_chain=ns_chain, class_chain=[], name=name)
                entities.append(RawEntity(
                    entity_type="interface", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))

        elif node.type in ("type_alias_declaration",):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_typescript_qname(namespace_chain=ns_chain, class_chain=[], name=name)
                entities.append(RawEntity(
                    entity_type="type_alias", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))

        elif node.type in ("enum_declaration",):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_typescript_qname(namespace_chain=ns_chain, class_chain=[], name=name)
                entities.append(RawEntity(
                    entity_type="enum", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))

        elif node.type == "import_statement":
            name = _node_text(node, source)[:200]
            qname = build_typescript_qname(namespace_chain=[], class_chain=[], name=f"import:L{node.start_point[0]+1}")
            entities.append(RawEntity(
                entity_type="import", name=name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))

        elif node.type == "export_statement":
            name = _node_text(node, source)[:200]
            qname = build_typescript_qname(namespace_chain=[], class_chain=[], name=f"export:L{node.start_point[0]+1}")
            entities.append(RawEntity(
                entity_type="export", name=name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))

        for child in reversed(node.children):
            stack.append((child, ns_chain, class_chain, parent_qname))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# Java extractor
# ─────────────────────────────────────────────────────────────────────────────

def _extract_java(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract Java entities: package, imports, classes, interfaces, methods, fields."""
    entities: list[RawEntity] = []
    source = result.source_bytes
    package_name: str | None = None

    # First pass: find package declaration
    stack_pre = [result.raw_tree.root_node]
    while stack_pre:
        node = stack_pre.pop()
        if node.type == "package_declaration":
            for ch in node.children:
                if ch.type in ("scoped_identifier", "identifier"):
                    package_name = _node_text(ch, source)
                    break
            break
        for child in reversed(node.children):
            stack_pre.append(child)

    stack = [(result.raw_tree.root_node, [], None)]
    while stack:
        node, class_chain, parent_qname = stack.pop()

        if node.type in ("class_declaration", "interface_declaration", "enum_declaration"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = "class" if node.type == "class_declaration" else \
                              "interface" if node.type == "interface_declaration" else "enum"
                qname = build_java_qname(
                    package=package_name, class_chain=class_chain, name=name
                )
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname,
                    metadata={"package": package_name},
                ))
                for child in reversed(node.children):
                    stack.append((child, class_chain + [name], qname))
                continue

        elif node.type in ("method_declaration", "constructor_declaration"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = "constructor" if node.type == "constructor_declaration" else "method"
                qname = build_java_qname(
                    package=package_name, class_chain=class_chain, name=name
                )
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))

        elif node.type == "import_declaration":
            name = _node_text(node, source).strip().rstrip(";")
            qname = build_java_qname(package=None, class_chain=[], name=f"import:{name}")
            entities.append(RawEntity(
                entity_type="import", name=name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))

        for child in reversed(node.children):
            stack.append((child, class_chain, parent_qname))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# C# extractor
# ─────────────────────────────────────────────────────────────────────────────

def _extract_csharp(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract C# entities: namespaces, classes, interfaces, methods, properties."""
    entities: list[RawEntity] = []
    source = result.source_bytes
    stack = [(result.raw_tree.root_node, None, [], None)]  # node, ns, class_chain, parent_qname

    while stack:
        node, ns, class_chain, parent_qname = stack.pop()

        if node.type == "namespace_declaration":
            name_node = _child_by_field(node, "name")
            ns_name = _node_text(name_node, source) if name_node else ns
            qname = build_csharp_qname(namespace=None, class_chain=[], name=ns_name or "")
            entities.append(RawEntity(
                entity_type="namespace", name=ns_name or "", qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))
            for child in reversed(node.children):
                stack.append((child, ns_name, class_chain, qname))
            continue

        elif node.type in ("class_declaration", "interface_declaration", "struct_declaration", "enum_declaration"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = node.type.replace("_declaration", "")
                qname = build_csharp_qname(namespace=ns, class_chain=class_chain, name=name)
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={"namespace": ns},
                ))
                for child in reversed(node.children):
                    stack.append((child, ns, class_chain + [name], qname))
                continue

        elif node.type in ("method_declaration", "constructor_declaration", "property_declaration"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = node.type.replace("_declaration", "")
                qname = build_csharp_qname(namespace=ns, class_chain=class_chain, name=name)
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))

        elif node.type == "using_directive":
            name = _node_text(node, source).strip()
            qname = build_csharp_qname(namespace=None, class_chain=[], name=f"import:{name}")
            entities.append(RawEntity(
                entity_type="import", name=name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))

        for child in reversed(node.children):
            stack.append((child, ns, class_chain, parent_qname))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# Go extractor
# ─────────────────────────────────────────────────────────────────────────────

def _extract_go(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract Go entities: package, imports, functions, methods, structs, interfaces."""
    entities: list[RawEntity] = []
    source = result.source_bytes
    package_name: str | None = None

    # First pass: package declaration
    for child in result.raw_tree.root_node.children:
        if child.type == "package_clause":
            name_node = _child_by_field(child, "name") or (
                child.children[-1] if child.children else None
            )
            if name_node:
                package_name = _node_text(name_node, source)
            break

    stack = [result.raw_tree.root_node]
    while stack:
        node = stack.pop()

        if node.type == "function_declaration":
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                qname = build_go_qname(package=package_name, receiver_type=None, name=name)
                entities.append(RawEntity(
                    entity_type="function", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=None, metadata={"package": package_name},
                ))

        elif node.type == "method_declaration":
            name_node = _child_by_field(node, "name")
            receiver = _child_by_field(node, "receiver")
            receiver_type = None
            if receiver:
                for ch in receiver.children:
                    if ch.type in ("type_identifier", "pointer_type"):
                        receiver_type = _node_text(ch, source).strip("*")
                        break
            if name_node:
                name = _node_text(name_node, source)
                qname = build_go_qname(package=package_name, receiver_type=receiver_type, name=name)
                entities.append(RawEntity(
                    entity_type="method", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=None,
                    metadata={"package": package_name, "receiver_type": receiver_type},
                ))

        elif node.type == "type_declaration":
            for child in node.children:
                if child.type == "type_spec":
                    name_node = _child_by_field(child, "name")
                    type_node = _child_by_field(child, "type")
                    if name_node:
                        name = _node_text(name_node, source)
                        entity_type = "struct" if (type_node and type_node.type == "struct_type") \
                                     else "interface" if (type_node and type_node.type == "interface_type") \
                                     else "type_alias"
                        qname = build_go_qname(package=package_name, receiver_type=None, name=name)
                        entities.append(RawEntity(
                            entity_type=entity_type, name=name, qualified_name=qname,
                            start_byte=child.start_byte, end_byte=child.end_byte,
                            start_line=child.start_point[0], start_column=child.start_point[1],
                            end_line=child.end_point[0], end_column=child.end_point[1],
                            parent_qualified_name=None, metadata={"package": package_name},
                        ))

        elif node.type == "import_declaration":
            for child in node.children:
                if child.type in ("import_spec", "import_spec_list"):
                    name = _node_text(child, source)[:200]
                    qname = build_go_qname(package=package_name, receiver_type=None, name=f"import:L{node.start_point[0]+1}")
                    entities.append(RawEntity(
                        entity_type="import", name=name, qualified_name=qname,
                        start_byte=node.start_byte, end_byte=node.end_byte,
                        start_line=node.start_point[0], start_column=node.start_point[1],
                        end_line=node.end_point[0], end_column=node.end_point[1],
                        parent_qualified_name=None, metadata={"package": package_name},
                    ))
                    break

        for child in reversed(node.children):
            stack.append(child)

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# C++ extractor
# ─────────────────────────────────────────────────────────────────────────────

def _extract_cpp(result: ParseResult, file_id: str, relative_path: str) -> list[RawEntity]:
    """Extract C++ entities: namespaces, classes, structs, functions, methods, templates."""
    entities: list[RawEntity] = []
    source = result.source_bytes
    stack = [(result.raw_tree.root_node, [], [], None)]  # node, ns_chain, class_chain, parent_qname

    while stack:
        node, ns_chain, class_chain, parent_qname = stack.pop()

        if node.type == "namespace_definition":
            name_node = _child_by_field(node, "name")
            ns_name = _node_text(name_node, source) if name_node else "anonymous"
            qname = build_cpp_qname(namespace_chain=ns_chain, class_chain=[], name=ns_name)
            entities.append(RawEntity(
                entity_type="namespace", name=ns_name, qualified_name=qname,
                start_byte=node.start_byte, end_byte=node.end_byte,
                start_line=node.start_point[0], start_column=node.start_point[1],
                end_line=node.end_point[0], end_column=node.end_point[1],
                parent_qualified_name=parent_qname, metadata={},
            ))
            for child in reversed(node.children):
                stack.append((child, ns_chain + [ns_name], class_chain, qname))
            continue

        elif node.type in ("class_specifier", "struct_specifier"):
            name_node = _child_by_field(node, "name")
            if name_node:
                name = _node_text(name_node, source)
                entity_type = "class" if node.type == "class_specifier" else "struct"
                qname = build_cpp_qname(namespace_chain=ns_chain, class_chain=class_chain, name=name)
                entities.append(RawEntity(
                    entity_type=entity_type, name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))
                for child in reversed(node.children):
                    stack.append((child, ns_chain, class_chain + [name], qname))
                continue

        elif node.type == "function_definition":
            declarator = _child_by_field(node, "declarator")
            if declarator:
                # Navigate to the function name
                name_node = _child_by_field(declarator, "declarator") or declarator
                name = _node_text(name_node, source).split("(")[0].split("::")[-1].strip()
                if name:
                    entity_type = "method" if class_chain else "function"
                    qname = build_cpp_qname(namespace_chain=ns_chain, class_chain=class_chain, name=name)
                    entities.append(RawEntity(
                        entity_type=entity_type, name=name, qualified_name=qname,
                        start_byte=node.start_byte, end_byte=node.end_byte,
                        start_line=node.start_point[0], start_column=node.start_point[1],
                        end_line=node.end_point[0], end_column=node.end_point[1],
                        parent_qualified_name=parent_qname, metadata={},
                    ))

        elif node.type == "preproc_include":
            path_node = _child_by_field(node, "path")
            if path_node:
                name = _node_text(path_node, source)
                qname = build_cpp_qname(namespace_chain=[], class_chain=[], name=f"include:{name}")
                entities.append(RawEntity(
                    entity_type="import", name=name, qualified_name=qname,
                    start_byte=node.start_byte, end_byte=node.end_byte,
                    start_line=node.start_point[0], start_column=node.start_point[1],
                    end_line=node.end_point[0], end_column=node.end_point[1],
                    parent_qualified_name=parent_qname, metadata={},
                ))

        for child in reversed(node.children):
            stack.append((child, ns_chain, class_chain, parent_qname))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# Generic structural extractor (Level 2 languages)
# ─────────────────────────────────────────────────────────────────────────────

def _extract_generic_structural(
    result: ParseResult, file_id: str, relative_path: str, language: str
) -> list[RawEntity]:
    """Generic extractor for Level 2 parsers (JSON/YAML/HTML/CSS/SQL/Markdown).

    For tree-sitter-based L2 parsers: extracts top-level named nodes.
    For dict/list raw_trees (JSON/YAML): extracts top-level keys.
    For list raw_trees (Markdown/SQL): extracts heading or statement entities.
    """
    entities: list[RawEntity] = []

    if result.raw_tree is None:
        return entities

    lang_lower = language.lower()

    # JSON/YAML: raw_tree is a Python dict
    if isinstance(result.raw_tree, dict):
        for i, key in enumerate(list(result.raw_tree.keys())[:200]):
            qname = build_generic_qname(context_chain=[], name=str(key))
            entities.append(RawEntity(
                entity_type="variable",
                name=str(key),
                qualified_name=qname,
                start_byte=0, end_byte=0,
                start_line=i, start_column=0,
                end_line=i, end_column=0,
                metadata={"source": lang_lower},
            ))

    # Markdown: raw_tree is list of {level, text, line}
    elif lang_lower == "markdown" and isinstance(result.raw_tree, list):
        for heading in result.raw_tree:
            qname = build_generic_qname(context_chain=[], name=heading.get("text", ""))
            entities.append(RawEntity(
                entity_type="docstring",
                name=heading.get("text", ""),
                qualified_name=qname,
                start_byte=0, end_byte=0,
                start_line=heading.get("line", 0),
                start_column=0, end_line=heading.get("line", 0), end_column=0,
                metadata={"heading_level": heading.get("level", 1), "source": "markdown"},
            ))

    # SQL: raw_tree is list of sqlglot expressions
    elif lang_lower == "sql" and isinstance(result.raw_tree, list):
        for i, stmt in enumerate(result.raw_tree):
            if stmt is None:
                continue
            stmt_type = type(stmt).__name__
            qname = build_generic_qname(context_chain=[], name=f"{stmt_type}:stmt{i}")
            entities.append(RawEntity(
                entity_type="variable",
                name=f"{stmt_type} (stmt {i+1})",
                qualified_name=qname,
                start_byte=0, end_byte=0,
                start_line=i, start_column=0,
                end_line=i, end_column=0,
                metadata={"statement_type": stmt_type, "source": "sql"},
            ))

    # Tree-sitter L2 (HTML/CSS): extract named root-level nodes
    elif hasattr(result.raw_tree, "root_node"):
        root = result.raw_tree.root_node
        for child in root.children:
            if child.is_named and child.type not in ("comment", "ERROR"):
                name = child.type
                qname = build_generic_qname(context_chain=[], name=f"{name}:L{child.start_point[0]+1}")
                entities.append(RawEntity(
                    entity_type="variable",
                    name=name,
                    qualified_name=qname,
                    start_byte=child.start_byte,
                    end_byte=child.end_byte,
                    start_line=child.start_point[0],
                    start_column=child.start_point[1],
                    end_line=child.end_point[0],
                    end_column=child.end_point[1],
                    metadata={"source": lang_lower},
                ))

    return entities
