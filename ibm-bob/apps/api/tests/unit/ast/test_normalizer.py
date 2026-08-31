"""Unit tests for NormalizationEngine and EntityExtractor."""

from app.analysis.ast.normalization.normalizer import NormalizationEngine
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parsers.treesitter.python_parser import PythonParser
from app.analysis.ast.parsers.treesitter.java_parser import JavaParser


def test_normalizer_python():
    parser = PythonParser()
    code = (
        "import os\n\n"
        "class User:\n"
        "    def __init__(self, name: str):\n"
        "        self.name = name\n\n"
        "    def get_name(self) -> str:\n"
        "        return self.name\n\n"
        "def main():\n"
        "    u = User('bob')\n"
    ).encode("utf-8")

    req = ParseRequest(
        file_id="f1",
        absolute_path="/tmp/user.py",
        relative_path="models/user.py",
        source_bytes=code,
        language="Python",
    )
    parse_result = parser.parse(req)

    engine = NormalizationEngine()
    result = engine.normalize(
        parse_result=parse_result,
        parser_run_id="pr1",
        file_id="f1",
        scan_id="s1",
        relative_path="models/user.py",
        language="Python",
    )

    assert len(result.ast_nodes) > 0
    assert len(result.entities) >= 4  # import, class User, __init__, get_name, main

    entity_names = [e.name for e in result.entities]
    assert "User" in entity_names
    assert "__init__" in entity_names
    assert "get_name" in entity_names
    assert "main" in entity_names

    # Check qualified names
    user_entity = next(e for e in result.entities if e.name == "User")
    assert user_entity.qualified_name == "models.user.User"

    init_entity = next(e for e in result.entities if e.name == "__init__")
    assert init_entity.qualified_name == "models.user.User.__init__"

    assert result.metric is not None
    assert result.metric.class_count == 1
    assert result.metric.function_count == 3  # __init__, get_name, main
    assert result.metric.import_count == 1


def test_normalizer_java():
    parser = JavaParser()
    code = (
        "package com.ibm.bob;\n\n"
        "import java.util.List;\n\n"
        "public class Service {\n"
        "    public void run() {}\n"
        "}\n"
    ).encode("utf-8")

    req = ParseRequest(
        file_id="f2",
        absolute_path="/tmp/Service.java",
        relative_path="com/ibm/bob/Service.java",
        source_bytes=code,
        language="Java",
    )
    parse_result = parser.parse(req)

    engine = NormalizationEngine()
    result = engine.normalize(
        parse_result=parse_result,
        parser_run_id="pr2",
        file_id="f2",
        scan_id="s2",
        relative_path="com/ibm/bob/Service.java",
        language="Java",
    )

    assert len(result.entities) >= 3  # import, class Service, method run
    service_entity = next(e for e in result.entities if e.name == "Service")
    assert service_entity.qualified_name == "com.ibm.bob.Service"

    run_entity = next(e for e in result.entities if e.name == "run")
    assert run_entity.qualified_name == "com.ibm.bob.Service.run"
