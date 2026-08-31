"""Unit tests for individual language parsers."""

import pytest
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parser_core.parse_result import ParseStatus
from app.analysis.ast.parsers.treesitter.python_parser import PythonParser
from app.analysis.ast.parsers.treesitter.javascript_parser import JavaScriptParser
from app.analysis.ast.parsers.treesitter.typescript_parser import TypeScriptParser
from app.analysis.ast.parsers.treesitter.java_parser import JavaParser
from app.analysis.ast.parsers.treesitter.csharp_parser import CSharpParser
from app.analysis.ast.parsers.treesitter.go_parser import GoParser
from app.analysis.ast.parsers.treesitter.cpp_parser import CppParser
from app.analysis.ast.parsers.level2.json_parser import JSONParser
from app.analysis.ast.parsers.level2.yaml_parser import YAMLParser
from app.analysis.ast.parsers.level2.sql_parser import SQLParser
from app.analysis.ast.parsers.level2.markdown_parser import MarkdownParser


def test_python_parser():
    parser = PythonParser()
    req = ParseRequest(
        file_id="1",
        absolute_path="/tmp/test.py",
        relative_path="test.py",
        source_bytes=b"def hello(name: str) -> str:\n    return f'Hello {name}'\n",
        language="Python",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS
    assert res.raw_tree is not None
    assert len(res.diagnostics) == 0


def test_python_parser_syntax_error():
    parser = PythonParser()
    req = ParseRequest(
        file_id="2",
        absolute_path="/tmp/bad.py",
        relative_path="bad.py",
        source_bytes=b"def broken(\n",
        language="Python",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS_WITH_ERRORS
    assert len(res.diagnostics) > 0


def test_typescript_parser():
    parser = TypeScriptParser()
    req = ParseRequest(
        file_id="3",
        absolute_path="/tmp/App.tsx",
        relative_path="App.tsx",
        source_bytes=b"export interface User { id: string; }\nexport const App = () => <div>Hello</div>;\n",
        language="TypeScript",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS
    assert res.raw_tree is not None


def test_java_parser():
    parser = JavaParser()
    req = ParseRequest(
        file_id="4",
        absolute_path="/tmp/Main.java",
        relative_path="Main.java",
        source_bytes=b"package com.example;\npublic class Main { public static void main(String[] args) {} }\n",
        language="Java",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS


def test_csharp_parser():
    parser = CSharpParser()
    req = ParseRequest(
        file_id="5",
        absolute_path="/tmp/Program.cs",
        relative_path="Program.cs",
        source_bytes=b"namespace Test;\npublic class Program { public static void Main() {} }\n",
        language="C#",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS


def test_go_parser():
    parser = GoParser()
    req = ParseRequest(
        file_id="6",
        absolute_path="/tmp/main.go",
        relative_path="main.go",
        source_bytes=b"package main\nimport \"fmt\"\nfunc main() { fmt.Println(\"Hi\") }\n",
        language="Go",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS


def test_cpp_parser():
    parser = CppParser()
    req = ParseRequest(
        file_id="7",
        absolute_path="/tmp/main.cpp",
        relative_path="main.cpp",
        source_bytes=b"#include <iostream>\nint main() { std::cout << \"Hi\"; return 0; }\n",
        language="C++",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS


def test_json_parser():
    parser = JSONParser()
    req = ParseRequest(
        file_id="8",
        absolute_path="/tmp/config.json",
        relative_path="config.json",
        source_bytes=b"{\"name\": \"ibmbob\", \"version\": \"0.2.0\"}",
        language="JSON",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS
    assert isinstance(res.raw_tree, dict)
    assert res.raw_tree["name"] == "ibmbob"


def test_yaml_parser():
    parser = YAMLParser()
    req = ParseRequest(
        file_id="9",
        absolute_path="/tmp/docker-compose.yml",
        relative_path="docker-compose.yml",
        source_bytes=b"version: '3.8'\nservices:\n  api:\n    image: bob\n",
        language="YAML",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS
    assert isinstance(res.raw_tree, dict)


def test_sql_parser():
    parser = SQLParser()
    req = ParseRequest(
        file_id="10",
        absolute_path="/tmp/schema.sql",
        relative_path="schema.sql",
        source_bytes=b"CREATE TABLE users (id INT PRIMARY KEY, name VARCHAR(100));",
        language="SQL",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS


def test_markdown_parser():
    parser = MarkdownParser()
    req = ParseRequest(
        file_id="11",
        absolute_path="/tmp/README.md",
        relative_path="README.md",
        source_bytes=b"# Header 1\n\nSome text.\n\n## Subheader 2\n",
        language="Markdown",
    )
    res = parser.parse(req)
    assert res.status == ParseStatus.SUCCESS
    assert len(res.raw_tree) == 2
    assert res.raw_tree[0]["text"] == "Header 1"
