"""Unit tests for ParserRegistry."""

import pytest
from app.analysis.ast.parser_core.parser_registry import ParserRegistry
from app.analysis.ast.parsers.treesitter.python_parser import PythonParser
from app.analysis.ast.parsers.treesitter.javascript_parser import JavaScriptParser
from app.analysis.ast.registry_setup import get_parser_registry


def test_parser_registry_registration():
    registry = ParserRegistry()
    py_parser = PythonParser()
    registry.register(py_parser)

    assert len(registry) == 1
    assert registry.get("Python") is py_parser
    assert registry.get("python") is py_parser
    assert registry.get_by_extension(".py") is py_parser
    assert registry.supports("Python")
    assert not registry.supports("Ruby")


def test_duplicate_registration_raises():
    registry = ParserRegistry()
    registry.register(PythonParser())
    with pytest.raises(ValueError, match="already registered"):
        registry.register(PythonParser())


def test_default_registry_bootstrap():
    registry = get_parser_registry()
    assert len(registry) >= 13
    assert "Python" in registry.list_supported_languages()
    assert "TypeScript" in registry.list_supported_languages()
    assert "Java" in registry.list_supported_languages()
    assert "C#" in registry.list_supported_languages()
    assert "Go" in registry.list_supported_languages()
    assert "C++" in registry.list_supported_languages()
