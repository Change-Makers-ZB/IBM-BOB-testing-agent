"""DeclarationIndexer — extracts symbols and declarations from entities and syntax nodes."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass, field
from typing import Any

from app.analysis.ast.normalization.entity_extractor import RawEntity
from app.analysis.symbol.symbol_table import SymbolTable, det_symbol_id
from app.models.symbol import SymbolKind


def det_declaration_id(scan_id: str, symbol_id: str, start_line: int, start_col: int) -> str:
    """Generate a deterministic UUID string for a SymbolDeclaration."""
    raw = f"{scan_id}:{symbol_id}:{start_line}:{start_col}"
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return str(uuid.UUID(digest[:32]))


@dataclass
class RawSymbol:
    """Dataclass representing a symbol before DB persistence."""
    id: str
    scan_id: str
    file_id: str
    scope_id: str | None
    name: str
    qualified_name: str
    symbol_kind: str
    language: str
    declaration_node_id: str | None
    parent_symbol_id: str | None
    visibility: str
    is_exported: bool
    is_imported: bool
    is_external: bool
    start_byte: int
    end_byte: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    metadata: dict = field(default_factory=dict)


@dataclass
class RawDeclaration:
    """Dataclass representing a symbol declaration before DB persistence."""
    id: str
    scan_id: str
    symbol_id: str
    file_id: str
    node_id: str | None
    scope_id: str | None
    name: str
    declaration_kind: str
    start_byte: int
    end_byte: int
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    modifiers: dict = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)


class DeclarationIndexer:
    """Indexes entities and registers them into SymbolTables."""

    ENTITY_KIND_MAP = {
        "function": SymbolKind.FUNCTION.value,
        "method": SymbolKind.METHOD.value,
        "constructor": SymbolKind.CONSTRUCTOR.value,
        "class": SymbolKind.CLASS.value,
        "interface": SymbolKind.INTERFACE.value,
        "struct": SymbolKind.CLASS.value,
        "enum": SymbolKind.ENUM.value,
        "import": SymbolKind.IMPORT_ALIAS.value,
        "export": SymbolKind.VARIABLE.value,
        "type_alias": SymbolKind.TYPE.value,
        "variable": SymbolKind.VARIABLE.value,
        "namespace": SymbolKind.NAMESPACE.value,
        "package": SymbolKind.PACKAGE.value,
    }

    def index_entities(
        self,
        *,
        scan_id: str,
        file_id: str,
        language: str,
        entities: list[RawEntity],
        global_symbol_table: SymbolTable,
    ) -> tuple[list[RawSymbol], list[RawDeclaration]]:
        """Index ProgramEntities into Symbols and SymbolDeclarations."""
        symbols: list[RawSymbol] = []
        declarations: list[RawDeclaration] = []

        qname_symbol_map: dict[str, str] = {}

        for ent in entities:
            s_kind = self.ENTITY_KIND_MAP.get(ent.entity_type, SymbolKind.UNKNOWN.value)
            s_id = det_symbol_id(scan_id, file_id, ent.qualified_name, s_kind, ent.start_line, ent.start_column)

            parent_id = qname_symbol_map.get(ent.parent_qualified_name or "") if ent.parent_qualified_name else None
            qname_symbol_map[ent.qualified_name] = s_id

            is_imported = ent.entity_type == "import"
            is_exported = ent.entity_type == "export" or ent.metadata.get("is_exported", False)

            raw_s = RawSymbol(
                id=s_id,
                scan_id=scan_id,
                file_id=file_id,
                scope_id=global_symbol_table.scope_id,
                name=ent.name,
                qualified_name=ent.qualified_name,
                symbol_kind=s_kind,
                language=language,
                declaration_node_id=None,
                parent_symbol_id=parent_id,
                visibility=ent.metadata.get("visibility", "public"),
                is_exported=is_exported,
                is_imported=is_imported,
                is_external=False,
                start_byte=ent.start_byte,
                end_byte=ent.end_byte,
                start_line=ent.start_line,
                start_column=ent.start_column,
                end_line=ent.end_line,
                end_column=ent.end_column,
                metadata=ent.metadata,
            )
            symbols.append(raw_s)

            d_id = det_declaration_id(scan_id, s_id, ent.start_line, ent.start_column)
            raw_d = RawDeclaration(
                id=d_id,
                scan_id=scan_id,
                symbol_id=s_id,
                file_id=file_id,
                node_id=None,
                scope_id=global_symbol_table.scope_id,
                name=ent.name,
                declaration_kind=ent.entity_type,
                start_byte=ent.start_byte,
                end_byte=ent.end_byte,
                start_line=ent.start_line,
                start_column=ent.start_column,
                end_line=ent.end_line,
                end_column=ent.end_column,
                modifiers=ent.metadata,
                metadata={},
            )
            declarations.append(raw_d)

            # Define in global symbol table
            global_symbol_table.define(ent.name, {
                "id": s_id,
                "name": ent.name,
                "qualified_name": ent.qualified_name,
                "kind": s_kind,
                "file_id": file_id,
            })

        return symbols, declarations
