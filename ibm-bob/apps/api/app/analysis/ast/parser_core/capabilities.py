"""
ParserCapabilities — declares what structural elements a language parser supports.

Each LanguageParser exposes a ParserCapabilities instance so future analysis
stages can reason about language differences without hard-coding per-language logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ParserCapabilities:
    """Immutable capability declaration for a language parser.

    All flags default to False. Each parser opts in to what it actually supports.
    This prevents future phases from assuming capabilities that don't exist.
    """

    # Structural constructs
    supports_functions: bool = False
    supports_classes: bool = False
    supports_interfaces: bool = False
    supports_methods: bool = False
    supports_constructors: bool = False
    supports_parameters: bool = False
    supports_variables: bool = False
    supports_constants: bool = False
    supports_fields: bool = False
    supports_properties: bool = False
    supports_structs: bool = False

    # Module system
    supports_imports: bool = False
    supports_exports: bool = False
    supports_namespaces: bool = False
    supports_packages: bool = False
    supports_modules: bool = False

    # Type system
    supports_types: bool = False
    supports_generics: bool = False
    supports_enums: bool = False
    supports_type_aliases: bool = False

    # Metadata / documentation
    supports_decorators: bool = False
    supports_annotations: bool = False
    supports_comments: bool = False
    supports_docstrings: bool = False

    # Execution model
    supports_async: bool = False
    supports_generators: bool = False
    supports_exceptions: bool = False

    # Advanced
    supports_templates: bool = False       # C++ templates
    supports_generics_bounds: bool = False  # Java/Kotlin bounded generics
    supports_visibility: bool = False      # public/private/protected

    # Parser level
    parser_level: int = 1  # 1=Full, 2=Structural, 3=Documentation

    def to_dict(self) -> dict:
        """Serialize capabilities to a plain dictionary."""
        return {k: v for k, v in self.__dict__.items()}
