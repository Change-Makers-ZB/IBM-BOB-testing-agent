"""SymbolResolutionEngine — orchestrates multi-stage symbol resolution across a scan."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from app.analysis.symbol.cycle_detector import DependencyCycleDetector, ModuleCycle
from app.analysis.symbol.declaration_indexer import DeclarationIndexer, RawDeclaration, RawSymbol
from app.analysis.symbol.import_resolver import ImportResolver
from app.analysis.symbol.reference_extractor import RawReference, ReferenceExtractor
from app.analysis.symbol.scope_builder import RawScope, ScopeBuilder
from app.analysis.symbol.stdlib_registry import StandardLibraryRegistry
from app.analysis.symbol.symbol_table import SymbolTable, det_symbol_id
from app.models.dependency import DependencyType
from app.models.symbol_reference import ResolutionStatus


@dataclass
class RawModule:
    """Dataclass representing a module before DB persistence."""
    id: str
    scan_id: str
    file_id: str
    module_name: str
    qualified_name: str
    language: str
    package: str | None
    namespace: str | None
    path: str
    parent_module_id: str | None = None
    metadata: dict = field(default_factory=dict)


@dataclass
class RawDependency:
    """Dataclass representing a module dependency before DB persistence."""
    id: str
    scan_id: str
    source_module_id: str
    target_module_id: str | None
    dependency_type: str
    source_reference_id: str | None
    imported_symbol: str | None
    alias: str | None
    confidence: float
    resolution_status: str
    metadata: dict = field(default_factory=dict)


@dataclass
class SymbolScanAnalysis:
    """Complete output of Phase 3 symbol analysis for a scan."""
    modules: list[RawModule] = field(default_factory=list)
    scopes: list[RawScope] = field(default_factory=list)
    symbols: list[RawSymbol] = field(default_factory=list)
    declarations: list[RawDeclaration] = field(default_factory=list)
    references: list[RawReference] = field(default_factory=list)
    dependencies: list[RawDependency] = field(default_factory=list)
    cycles: list[ModuleCycle] = field(default_factory=list)
    resolved_count: int = 0
    unresolved_count: int = 0
    ambiguous_count: int = 0
    external_count: int = 0
    duration_ms: float = 0.0


class SymbolResolutionEngine:
    """Multi-stage resolution orchestrator."""

    def __init__(self) -> None:
        self.scope_builder = ScopeBuilder()
        self.indexer = DeclarationIndexer()
        self.ref_extractor = ReferenceExtractor()
        self.import_resolver = ImportResolver()
        self.cycle_detector = DependencyCycleDetector()

    def analyze_scan(
        self,
        *,
        scan_id: str,
        files_payload: list[dict[str, Any]],
    ) -> SymbolScanAnalysis:
        """Analyze all files in a scan to resolve symbols, references, and dependencies.

        files_payload: list of dicts containing:
          - file_id: str
          - relative_path: str
          - language: str
          - ast_nodes: list[ASTNodeRecord]
          - entities: list[RawEntity]
        """
        t0 = time.perf_counter()
        analysis = SymbolScanAnalysis()

        all_rel_paths = {f["relative_path"] for f in files_payload}
        file_module_map: dict[str, str] = {}  # file_id -> module_id

        # 1. Create Modules
        for item in files_payload:
            f_id = item["file_id"]
            rel_path = item["relative_path"]
            lang = item["language"]
            mod_name = os_basename_no_ext(rel_path)
            qname = rel_path.replace("/", ".").replace("\\", ".")
            m_id = f"mod_{f_id}"

            file_module_map[f_id] = m_id
            analysis.modules.append(RawModule(
                id=m_id,
                scan_id=scan_id,
                file_id=f_id,
                module_name=mod_name,
                qualified_name=qname,
                language=lang,
                package=None,
                namespace=None,
                path=rel_path,
            ))

        # 2. Index Scopes, Symbols, Declarations & References per file
        global_symbol_map: dict[str, dict[str, Any]] = {}
        file_scopes_map: dict[str, list[RawScope]] = {}
        file_refs_map: dict[str, list[RawReference]] = {}

        for item in files_payload:
            f_id = item["file_id"]
            lang = item["language"]
            rel_path = item["relative_path"]
            nodes = item.get("ast_nodes", [])
            entities = item.get("entities", [])

            # Scopes
            scopes = self.scope_builder.build_file_scopes(
                scan_id=scan_id, file_id=f_id, ast_nodes=nodes
            )
            analysis.scopes.extend(scopes)
            file_scopes_map[f_id] = scopes

            global_scope_id = scopes[0].id if scopes else "global"
            table = SymbolTable(scope_id=global_scope_id, scope_type="global")

            # Symbols & Declarations
            syms, decls = self.indexer.index_entities(
                scan_id=scan_id,
                file_id=f_id,
                language=lang,
                entities=entities,
                global_symbol_table=table,
            )
            analysis.symbols.extend(syms)
            analysis.declarations.extend(decls)

            for s in syms:
                global_symbol_map[s.name] = {
                    "id": s.id,
                    "qname": s.qualified_name,
                    "file_id": f_id,
                    "kind": s.symbol_kind,
                }

            # References
            refs = self.ref_extractor.extract_references(
                scan_id=scan_id, file_id=f_id, ast_nodes=nodes
            )
            file_refs_map[f_id] = refs

        # 3. Multi-Stage Symbol & Import Resolution
        adj_list: dict[str, list[str]] = {}

        for item in files_payload:
            f_id = item["file_id"]
            lang = item["language"]
            rel_path = item["relative_path"]
            src_mod_id = file_module_map[f_id]
            entities = item.get("entities", [])
            refs = file_refs_map.get(f_id, [])

            # Resolve imports
            for ent in entities:
                if ent.entity_type == "import":
                    stmt = ent.metadata.get("statement", ent.name)
                    target_path, strategy = self.import_resolver.resolve_import(
                        source_relative_path=rel_path,
                        import_statement=stmt,
                        language=lang,
                        all_relative_paths=all_rel_paths,
                    )

                    target_mod_id = None
                    dep_status = ResolutionStatus.RESOLVED.value

                    if target_path:
                        for item2 in files_payload:
                            if item2["relative_path"] == target_path:
                                target_mod_id = file_module_map[item2["file_id"]]
                                break

                    if not target_mod_id:
                        if StandardLibraryRegistry.is_stdlib(lang, ent.name):
                            dep_status = ResolutionStatus.EXTERNAL.value
                            analysis.external_count += 1
                        else:
                            dep_status = ResolutionStatus.UNRESOLVED.value
                            analysis.unresolved_count += 1

                    dep_id = f"dep_{src_mod_id}_{len(analysis.dependencies)}"
                    analysis.dependencies.append(RawDependency(
                        id=dep_id,
                        scan_id=scan_id,
                        source_module_id=src_mod_id,
                        target_module_id=target_mod_id,
                        dependency_type=DependencyType.IMPORT.value,
                        source_reference_id=None,
                        imported_symbol=ent.name,
                        alias=None,
                        confidence=1.0 if target_mod_id else 0.8,
                        resolution_status=dep_status,
                        metadata={"strategy": strategy},
                    ))

                    if target_mod_id:
                        if src_mod_id not in adj_list:
                            adj_list[src_mod_id] = []
                        adj_list[src_mod_id].append(target_mod_id)

            # Resolve reference usages
            for ref in refs:
                target = global_symbol_map.get(ref.referenced_name)
                if target:
                    ref.resolution_status = ResolutionStatus.RESOLVED.value
                    ref.resolved_symbol_id = target["id"]
                    ref.resolution_reason = "Lexical & Global Scope Matching"
                    analysis.resolved_count += 1
                elif StandardLibraryRegistry.is_stdlib(lang, ref.referenced_name):
                    ref.resolution_status = ResolutionStatus.EXTERNAL.value
                    ref.resolution_reason = "Standard Library Module"
                    analysis.external_count += 1
                else:
                    ref.resolution_status = ResolutionStatus.UNRESOLVED.value
                    ref.resolution_reason = "No matching symbol declaration found"
                    analysis.unresolved_count += 1

                analysis.references.append(ref)

        # 4. Dependency Cycle Detection
        analysis.cycles = self.cycle_detector.detect_cycles(adj_list)
        analysis.duration_ms = (time.perf_counter() - t0) * 1000.0

        return analysis


def os_basename_no_ext(path: str) -> str:
    base = path.replace("\\", "/").split("/")[-1]
    return base.split(".")[0]
