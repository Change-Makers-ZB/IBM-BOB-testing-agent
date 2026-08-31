# IBM BOB — Phase 3: Symbol Intelligence Engine Architecture

## 1. System Overview

Phase 3 introduces the **Symbol Intelligence Engine** to the IBM BOB platform. Building on top of Phase 1 (Repository Catalog) and Phase 2 (AST/CST Engine), Phase 3 transforms structural syntax elements into a **semantic code representation**.

It answers key program analysis questions:
- What symbols exist across the codebase and what lexical scopes own them?
- Where is each symbol introduced (declaration) and where is it referenced (usage)?
- Which imports resolve to target module files?
- Which references are unresolved, ambiguous, standard library, or external?
- Which modules depend on other modules, and are there circular dependency cycles?

---

## 2. Architecture Layers

```
┌─────────────────────────────────────────────────────────┐
│                    Repository Files                     │
└────────────────────────────┬────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────┐
│                    AST / CST Nodes                      │
│                  (Tree-sitter Grammars)                 │
└────────────────────────────┬────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────┐
│                    Program Entities                     │
└────────────────────────────┬────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────┐
│                 Symbol Intelligence Engine              │
│  ┌──────────────┐   ┌──────────────┐   ┌─────────────┐  │
│  │ ScopeBuilder │   │ SymbolTable  │   │ Declaration │  │
│  └──────┬───────┘   └──────┬───────┘   └──────┬──────┘  │
│         │                  │                  │         │
│  ┌──────▼───────┐   ┌──────▼───────┐   ┌──────▼──────┐  │
│  │ ReferenceEx. │   │ ImportRes.   │   │ CycleDetect.│  │
│  └──────────────┘   └──────────────┘   └─────────────┘  │
└────────────────────────────┬────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────┐
│                 PostgreSQL Persistence                  │
│   modules | scopes | symbols | declarations |           │
│   references | dependencies                             │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Data Models & Relationships

- **Module (`Module`)**: Semantic module boundary representing files, packages, or namespaces.
- **Scope (`Scope`)**: Lexical scope tree preserving parent-child relationships (`GLOBAL`, `MODULE`, `CLASS`, `FUNCTION`, `METHOD`, `BLOCK`, `LOOP`, `LAMBDA`).
- **Symbol (`Symbol`)**: Resolved program symbol (`CLASS`, `INTERFACE`, `ENUM`, `FUNCTION`, `METHOD`, `VARIABLE`, `CONSTANT`, `FIELD`, `PROPERTY`, `IMPORT_ALIAS`).
- **SymbolDeclaration (`SymbolDeclaration`)**: Maps a symbol to its introducing CST node.
- **SymbolReference (`SymbolReference`)**: Records usages with explicit `resolution_status` (`RESOLVED`, `UNRESOLVED`, `AMBIGUOUS`, `EXTERNAL`, `DYNAMIC`, `UNSUPPORTED`).
- **Dependency (`Dependency`)**: Inter-module relationships (`IMPORT`, `INHERITANCE`, `IMPLEMENTATION`).

---

## 4. Multi-Stage Symbol Resolution Algorithm

1. **Stage 1**: Local scope lookup (`SymbolTable.lookup_local`)
2. **Stage 2**: Parent scope chain traversal (`SymbolTable.lookup`)
3. **Stage 3**: Module scope lookup
4. **Stage 4**: Import statement target resolution (`ImportResolver`)
5. **Stage 5**: Project-wide qualified name matching
6. **Stage 6**: Standard library verification (`StandardLibraryRegistry`)
7. **Stage 7**: External manifest detection (`package.json`, `pyproject.toml`, `pom.xml`, `go.mod`, etc.)
