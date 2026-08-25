"""
All built-in language definitions.

Each function returns a LanguageDefinition for that language.
Call register_all_languages(registry) to populate a LanguageRegistry.
"""

from __future__ import annotations

from app.analysis.language.language_definition import LanguageDefinition
from app.analysis.language.language_registry import LanguageRegistry


def python_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="Python",
        extensions=frozenset({".py", ".pyw", ".pyi"}),
        filenames=frozenset({"__init__.py", "setup.py", "conftest.py"}),
        is_source=True,
        parser_supported=True,  # tree-sitter-python available
        priority=10,
    )


def javascript_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="JavaScript",
        extensions=frozenset({".js", ".mjs", ".cjs", ".jsx"}),
        filenames=frozenset({"jest.config.js", "babel.config.js", "webpack.config.js"}),
        is_source=True,
        parser_supported=True,
        priority=10,
    )


def typescript_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="TypeScript",
        extensions=frozenset({".ts", ".tsx", ".mts", ".cts"}),
        filenames=frozenset({"tsconfig.json"}),
        is_source=True,
        parser_supported=True,
        priority=11,  # Higher than JS to prefer TS when ambiguous
    )


def java_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="Java",
        extensions=frozenset({".java"}),
        filenames=frozenset({"pom.xml", "build.gradle"}),
        is_source=True,
        parser_supported=True,
        priority=10,
    )


def csharp_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="C#",
        extensions=frozenset({".cs", ".csx"}),
        filenames=frozenset(),
        is_source=True,
        parser_supported=True,
        priority=10,
    )


def go_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="Go",
        extensions=frozenset({".go"}),
        filenames=frozenset({"go.mod", "go.sum"}),
        is_source=True,
        parser_supported=True,
        priority=10,
    )


def cpp_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="C++",
        extensions=frozenset({".cpp", ".cc", ".cxx", ".c", ".h", ".hpp", ".hxx"}),
        filenames=frozenset({"CMakeLists.txt"}),
        is_source=True,
        parser_supported=True,
        priority=10,
    )


def dart_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="Dart",
        extensions=frozenset({".dart"}),
        filenames=frozenset({"pubspec.yaml", "pubspec.lock"}),
        is_source=True,
        parser_supported=True,
        priority=10,
    )


def html_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="HTML",
        extensions=frozenset({".html", ".htm", ".xhtml"}),
        filenames=frozenset(),
        is_source=False,
        parser_supported=True,
        priority=5,
    )


def css_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="CSS",
        extensions=frozenset({".css", ".scss", ".sass", ".less"}),
        filenames=frozenset(),
        is_source=False,
        parser_supported=True,
        priority=5,
    )


def json_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="JSON",
        extensions=frozenset({".json", ".jsonc", ".json5"}),
        filenames=frozenset({
            "package.json", "package-lock.json", ".eslintrc", ".babelrc",
            "tsconfig.json",
        }),
        is_source=False,
        parser_supported=False,
        priority=3,
    )


def yaml_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="YAML",
        extensions=frozenset({".yaml", ".yml"}),
        filenames=frozenset({
            "docker-compose.yml", "docker-compose.yaml",
            ".github/workflows/*.yml",
        }),
        is_source=False,
        parser_supported=False,
        priority=3,
    )


def sql_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="SQL",
        extensions=frozenset({".sql"}),
        filenames=frozenset(),
        is_source=False,
        parser_supported=False,
        priority=5,
    )


def markdown_definition() -> LanguageDefinition:
    return LanguageDefinition(
        name="Markdown",
        extensions=frozenset({".md", ".mdx", ".markdown"}),
        filenames=frozenset({"README.md", "CHANGELOG.md", "CONTRIBUTING.md"}),
        is_source=False,
        parser_supported=False,
        priority=1,
    )


# ---------------------------------------------------------------------------
# Registry bootstrap
# ---------------------------------------------------------------------------

_BUILTIN_DEFINITIONS = [
    python_definition,
    javascript_definition,
    typescript_definition,
    java_definition,
    csharp_definition,
    go_definition,
    cpp_definition,
    dart_definition,
    html_definition,
    css_definition,
    json_definition,
    yaml_definition,
    sql_definition,
    markdown_definition,
]


def register_all_languages(registry: LanguageRegistry) -> None:
    """Populate the registry with all built-in language definitions."""
    for factory in _BUILTIN_DEFINITIONS:
        registry.register(factory())


def create_default_registry() -> LanguageRegistry:
    """Create and return a fully-populated LanguageRegistry."""
    registry = LanguageRegistry()
    register_all_languages(registry)
    return registry
