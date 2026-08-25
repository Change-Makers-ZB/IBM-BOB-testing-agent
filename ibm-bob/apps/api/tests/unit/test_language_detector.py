"""
Unit tests for LanguageDetector.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from app.analysis.language.language_detector import LanguageDetector
from app.analysis.language.language_registry import LanguageRegistry
from app.analysis.language.languages import create_default_registry


class TestLanguageRegistry:
    def test_default_registry_has_expected_languages(self):
        registry = create_default_registry()
        assert len(registry) >= 14

    def test_register_duplicate_raises(self):
        registry = LanguageRegistry()
        from app.analysis.language.language_definition import LanguageDefinition
        lang = LanguageDefinition(name="TestLang", extensions=frozenset({".tl"}))
        registry.register(lang)
        with pytest.raises(ValueError, match="already registered"):
            registry.register(lang)

    def test_get_by_name_case_insensitive(self):
        registry = create_default_registry()
        assert registry.get_by_name("python") is not None
        assert registry.get_by_name("PYTHON") is not None
        assert registry.get_by_name("Python") is not None

    def test_get_by_extension(self):
        registry = create_default_registry()
        assert registry.get_by_extension(".py").name == "Python"
        assert registry.get_by_extension(".ts").name == "TypeScript"
        assert registry.get_by_extension(".java").name == "Java"

    def test_unknown_extension_returns_none(self):
        registry = create_default_registry()
        assert registry.get_by_extension(".xyz123") is None

    def test_get_by_filename(self):
        registry = create_default_registry()
        result = registry.get_by_filename("tsconfig.json")
        assert result is not None


class TestLanguageDetector:
    def setup_method(self):
        self.detector = LanguageDetector()

    @pytest.mark.parametrize("filename,expected_language", [
        ("main.py", "Python"),
        ("app.ts", "TypeScript"),
        ("App.tsx", "TypeScript"),
        ("index.js", "JavaScript"),
        ("index.jsx", "JavaScript"),
        ("Main.java", "Java"),
        ("Program.cs", "C#"),
        ("main.go", "Go"),
        ("main.cpp", "C++"),
        ("main.c", "C++"),
        ("widget.dart", "Dart"),
        ("index.html", "HTML"),
        ("styles.css", "CSS"),
        ("styles.scss", "CSS"),
        ("config.yaml", "YAML"),
        ("config.yml", "YAML"),
        ("data.json", "JSON"),
        ("schema.sql", "SQL"),
        ("README.md", "Markdown"),
        ("CHANGELOG.md", "Markdown"),
    ])
    def test_detects_common_languages(self, filename: str, expected_language: str):
        path = Path(filename)
        result = self.detector.detect(path)
        assert result is not None, f"Expected {expected_language} for {filename}"
        assert result.name == expected_language

    def test_unknown_file_returns_none(self):
        result = self.detector.detect(Path("mystery.xyz123"))
        assert result is None

    def test_detect_name_returns_string(self):
        assert self.detector.detect_name(Path("main.py")) == "Python"
        assert self.detector.detect_name(Path("unknown.xyz")) is None

    def test_ts_has_higher_priority_than_json(self):
        # tsconfig.json should be detected as TypeScript (filename match)
        result = self.detector.detect(Path("tsconfig.json"))
        assert result is not None
        assert result.name == "TypeScript"

    def test_python_parser_supported(self):
        result = self.detector.detect(Path("test.py"))
        assert result is not None
        assert result.parser_supported is True

    def test_markdown_parser_not_supported(self):
        result = self.detector.detect(Path("README.md"))
        assert result is not None
        assert result.parser_supported is False
