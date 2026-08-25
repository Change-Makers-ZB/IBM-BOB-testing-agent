"""Language analysis package init."""
from app.analysis.language.language_definition import LanguageDefinition
from app.analysis.language.language_detector import LanguageDetector
from app.analysis.language.language_registry import LanguageRegistry
from app.analysis.language.languages import create_default_registry, register_all_languages

__all__ = [
    "LanguageDefinition",
    "LanguageDetector",
    "LanguageRegistry",
    "create_default_registry",
    "register_all_languages",
]
