# ADR-002: AST/CST Parser Architecture & Tree-sitter Selection

## Status
Accepted

## Context
Phase 2 requires converting raw source files discovered during Phase 1 ingestion into a structured representation (AST/CST) for downstream code intelligence (symbol indexing, call graphs, CFGs, and logic reasoning).

Key requirements:
1. Determinism and reproducibility across execution runs.
2. Zero code execution (cannot run or compile repository source).
3. Multi-language support (Python, JS, TS, Java, C#, Go, C++, etc.).
4. High performance (parsing hundreds of files per second).
5. Error tolerance (retaining syntax tree structures even when code contains syntax errors).

## Options Considered

### Option 1: Regex-based pattern matching
- **Pros**: Fast, zero external dependencies.
- **Cons**: Cannot handle nested blocks, multiline constructs, complex generics, or grammar ambiguities. Extremely fragile and non-deterministic on edge cases.
- **Decision**: Rejected.

### Option 2: Language-native parsers via sub-processes / CLI tools
- **Pros**: Exact language semantics (e.g. `javac` / `Roslyn` / `clang`).
- **Cons**: High latency per file, complex runtime dependencies (requires JDK, .NET SDK, Clang binary installations), non-uniform AST output structures, requires external code execution environment.
- **Decision**: Rejected.

### Option 3: LLM / AI-based parsing
- **Pros**: Can generate structural descriptions from prompt.
- **Cons**: Non-deterministic, high cost, rate-limited, prone to hallucination of line numbers and identifiers. Violates platform safety mandates.
- **Decision**: Rejected.

### Option 4: Tree-sitter (Selected)
- **Pros**:
  - Incremental, error-tolerant GLR parsing designed specifically for code intelligence tools.
  - High performance C-based core with official Python bindings (`tree-sitter`).
  - Standardized node attributes (`start_point`, `end_point`, `start_byte`, `end_byte`, `is_error`, `is_missing`).
  - Pre-compiled Python wheels for major languages (`tree-sitter-python`, `tree-sitter-typescript`, etc.).
  - Preserves Concrete Syntax Tree (CST) while allowing abstract semantic extraction.
- **Cons**: Grammars may lag behind cutting-edge language features slightly.

## Decision
Adopt **Tree-sitter** as the primary parser technology for Level 1 structural parsing, managed behind a unified `LanguageParser` interface and `ParserRegistry`.

For Level 2/3 documents (SQL, JSON, YAML, Markdown), use standard lightweight structural parsers (`sqlglot`, stdlib `json`, `pyyaml`, regex-markdown) behind the same `LanguageParser` abstraction.

## Consequences
- Fast, deterministic AST/CST generation without executing user code.
- All code structures normalized into `ASTNode` and `ProgramEntity` schema.
- System is isolated from runtime language environments (no JDK / .NET SDK required to parse Java or C#).
