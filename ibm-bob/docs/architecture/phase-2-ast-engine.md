# Phase 2: AST / CST Code Intelligence Engine Architecture

## Executive Summary

Phase 2 transforms the IBM BOB Software Logic Intelligence Platform from a file-level repository catalog into a **structurally aware code intelligence engine**. It introduces Tree-sitter powered static parsing, deterministic normalization into a unified `ProgramModel`, semantic entity extraction, diagnostic reporting, and persistent storing of Concrete Syntax Trees (CST) and Program Entities.

---

## Key Principles & Mandates

1. **Strict Determinism**: Zero non-deterministic parsing. Given identical source bytes and parser versions, the AST/CST nodes, entity IDs, and qualified names generated are identical.
2. **Zero Code Execution**: Repository code is NEVER executed or imported. All analysis is structural and static.
3. **No LLM Parsing**: Parsing relies strictly on formal grammars and deterministic tree traversal.
4. **Resilient & Isolated**: Parser syntax errors in a single file produce `ASTDiagnostic` records and `SUCCESS_WITH_ERRORS` status without crashing the overall repository scan.
5. **Multi-Language Architecture**: Parsers are organized into 3 support levels:
   - **Level 1 (Full Structural)**: Tree-sitter grammars (Python, JavaScript, TypeScript, Java, C#, Go, C++).
   - **Level 2 (Structural/Partial)**: Structural document parsers (HTML, CSS, JSON, YAML, SQL).
   - **Level 3 (Documentation)**: Heading/doc parsers (Markdown).

---

## Component Architecture

```
                       ┌─────────────────────────┐
                       │   FileRecord (Phase 1)  │
                       └────────────┬────────────┘
                                    │ source bytes
                                    ▼
                       ┌─────────────────────────┐
                       │     ParserRegistry      │
                       └────────────┬────────────┘
                                    │ lookup by language/extension
                                    ▼
                       ┌─────────────────────────┐
                       │     LanguageParser      │
                       └────────────┬────────────┘
                                    │ parse(ParseRequest)
                                    ▼
                       ┌─────────────────────────┐
                       │       ParseResult       │
                       │  (raw_tree, diagnostics)│
                       └────────────┬────────────┘
                                    │ normalize()
                                    ▼
                       ┌─────────────────────────┐
                       │   NormalizationEngine   │
                       └────────────┬────────────┘
                                    │ EntityExtractor + QualifiedNames
                                    ▼
  ┌───────────────────────────────────────────────────────────────────┐
  │                           ProgramModel                            │
  ├─────────────────┬─────────────────┬───────────────┬───────────────┤
  │   ParserRun     │    ASTNode      │ ProgramEntity │  ASTMetric    │
  └────────┬────────┴────────┬────────┴───────┬───────┴───────┬───────┘
           │                 │                │               │
           └─────────────────┼────────────────┴───────────────┘
                             ▼
                       ┌─────────────────────────┐
                       │      ASTRepository      │
                       └────────────┬────────────┘
                                    │ bulk_create()
                                    ▼
                       ┌─────────────────────────┐
                       │  PostgreSQL / SQLite    │
                       └─────────────────────────┘
```

---

## Data Models

### 1. `ParserRun`
Tracks the execution metadata of parsing a single file within a scan run.
- `id` (UUID PK)
- `file_id`, `scan_id` (FKs)
- `language`, `parser_name`, `parser_version`, `grammar_version`, `engine_version`
- `status` (`success`, `success_with_errors`, `failed`, `unsupported`)
- `parse_duration_ms`, `normalization_duration_ms`
- `ast_node_count`, `named_node_count`, `error_node_count`

### 2. `ASTNode`
Stores raw CST nodes with precise source coordinates.
- `id` (Deterministic UUID sha256 of `file_id:node_type:start_byte:end_byte`)
- `parser_run_id`, `file_id`, `parent_id`
- `node_type`, `named`, `field_name`, `sibling_index`, `depth`
- `start_byte`, `end_byte`, `start_line`, `start_column`, `end_line`, `end_column`
- `text_hash` (SHA-256 hash of node text, NOT source content)
- `is_error`, `is_missing`

### 3. `ProgramEntity`
Semantic high-level program elements extracted from the syntax tree.
- `id` (Deterministic UUID sha256 of `file_id:entity_type:qualified_name:start_line`)
- `entity_type` (`function`, `method`, `class`, `interface`, `import`, `export`, `struct`, `enum`, `variable`, etc.)
- `name`, `qualified_name`
- `start_line`, `start_column`, `end_line`, `end_column`
- `entity_metadata` (JSON for async flags, parameters, return type, superclasses, package/namespace)

### 4. `ASTDiagnostic`
Syntax errors and warnings discovered during parsing.
- `severity` (`info`, `warning`, `error`)
- `message`, `node_type`, `error_code`
- `start_line`, `start_column`, `end_line`, `end_column`

### 5. `ASTMetric`
Aggregate per-file summary statistics for rapid query and dashboard presentation.
- `ast_node_count`, `named_node_count`, `error_node_count`, `max_depth`
- `function_count`, `class_count`, `import_count`, `export_count`, `variable_count`, `comment_count`, `docstring_count`

---

## Qualified Name Strategies

Deterministic naming rules per language:

| Language | Format / Pattern | Example |
|---|---|---|
| **Python** | `module.ClassName.method_name` | `app.models.user.User.get_id` |
| **JavaScript** | `ClassName.methodName` | `UserController.getProfile` |
| **TypeScript** | `Namespace.ClassName.methodName` | `App.Services.AuthService.login` |
| **Java** | `package.ClassName.methodName` | `com.ibm.bob.Service.execute` |
| **C#** | `Namespace.ClassName.MethodName` | `IBM.Bob.Engine.Parse` |
| **Go** | `package.ReceiverType.MethodName` | `main.Server.Start` |
| **C++** | `namespace::ClassName::methodName` | `ibm::bob::Parser::parse` |

---

## API Endpoints

- `GET /api/v1/scans/{scan_id}/ast/summary` — Aggregate node, entity, and error statistics for a scan.
- `GET /api/v1/scans/{scan_id}/parser-status` — Breakdown of language parser status and file counts.
- `GET /api/v1/files/{file_id}/ast` — Full AST node tree for a file.
- `GET /api/v1/files/{file_id}/entities` — Paginated list of extracted program entities.
- `GET /api/v1/files/{file_id}/diagnostics` — Syntax diagnostics for a file.
- `GET /api/v1/entities/{entity_id}` — Single program entity lookup.
