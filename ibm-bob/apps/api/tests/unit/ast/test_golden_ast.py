"""Golden AST structure tests for Level 1 languages.

Verifies that normalized ProgramModel representations and ProgramEntities remain
stable and deterministic across parser versions and refactorings.
"""

from __future__ import annotations

from app.analysis.ast.normalization.normalizer import NormalizationEngine
from app.analysis.ast.parser_core.parse_request import ParseRequest
from app.analysis.ast.parsers.treesitter.cpp_parser import CppParser
from app.analysis.ast.parsers.treesitter.csharp_parser import CSharpParser
from app.analysis.ast.parsers.treesitter.go_parser import GoParser
from app.analysis.ast.parsers.treesitter.java_parser import JavaParser
from app.analysis.ast.parsers.treesitter.python_parser import PythonParser
from app.analysis.ast.parsers.treesitter.typescript_parser import TypeScriptParser


def test_golden_python_ast():
    parser = PythonParser()
    code = (
        b"import sys\n\n"
        b"class Calculator:\n"
        b"    def add(self, a: int, b: int) -> int:\n"
        b"        return a + b\n"
    )

    req = ParseRequest(
        file_id="golden_py",
        absolute_path="/src/calc.py",
        relative_path="src/calc.py",
        source_bytes=code,
        language="Python",
    )
    parse_res = parser.parse(req)
    assert parse_res.status.value == "success"

    norm = NormalizationEngine().normalize(
        parse_result=parse_res,
        parser_run_id="run_py",
        file_id="golden_py",
        scan_id="scan_1",
        relative_path="src/calc.py",
        language="Python",
    )

    entities = {e.name: e for e in norm.entities}
    assert "Calculator" in entities
    assert entities["Calculator"].entity_type == "class"
    assert entities["Calculator"].qualified_name == "src.calc.Calculator"

    assert "add" in entities
    assert entities["add"].entity_type == "method"
    assert entities["add"].qualified_name == "src.calc.Calculator.add"
    assert entities["add"].start_line >= 3


def test_golden_typescript_ast():
    parser = TypeScriptParser()
    code = (
        b"export interface User {\n"
        b"    id: string;\n"
        b"    name: string;\n"
        b"}\n\n"
        b"export class UserService {\n"
        b"    public getUser(id: string): User {\n"
        b"        return { id, name: 'Bob' };\n"
        b"    }\n"
        b"}\n"
    )

    req = ParseRequest(
        file_id="golden_ts",
        absolute_path="/src/user.ts",
        relative_path="src/user.ts",
        source_bytes=code,
        language="TypeScript",
    )
    parse_res = parser.parse(req)
    assert parse_res.status.value == "success"

    norm = NormalizationEngine().normalize(
        parse_result=parse_res,
        parser_run_id="run_ts",
        file_id="golden_ts",
        scan_id="scan_1",
        relative_path="src/user.ts",
        language="TypeScript",
    )

    entity_types = [e.entity_type for e in norm.entities]
    assert "interface" in entity_types
    assert "class" in entity_types
    assert "method" in entity_types


def test_golden_java_ast():
    parser = JavaParser()
    code = (
        b"package com.example.service;\n\n"
        b"import java.util.Optional;\n\n"
        b"public class OrderService {\n"
        b"    public void processOrder(String orderId) {}\n"
        b"}\n"
    )

    req = ParseRequest(
        file_id="golden_java",
        absolute_path="/src/OrderService.java",
        relative_path="com/example/service/OrderService.java",
        source_bytes=code,
        language="Java",
    )
    parse_res = parser.parse(req)
    assert parse_res.status.value == "success"

    norm = NormalizationEngine().normalize(
        parse_result=parse_res,
        parser_run_id="run_java",
        file_id="golden_java",
        scan_id="scan_1",
        relative_path="com/example/service/OrderService.java",
        language="Java",
    )

    service_ent = next(e for e in norm.entities if e.name == "OrderService")
    assert service_ent.qualified_name == "com.example.service.OrderService"


def test_golden_csharp_ast():
    parser = CSharpParser()
    code = (
        b"namespace System.Services;\n\n"
        b"public class PaymentProcessor {\n"
        b"    public bool ExecuteTransaction(decimal amount) => true;\n"
        b"}\n"
    )

    req = ParseRequest(
        file_id="golden_cs",
        absolute_path="/src/PaymentProcessor.cs",
        relative_path="src/PaymentProcessor.cs",
        source_bytes=code,
        language="C#",
    )
    parse_res = parser.parse(req)
    assert parse_res.status.value == "success"

    norm = NormalizationEngine().normalize(
        parse_result=parse_res,
        parser_run_id="run_cs",
        file_id="golden_cs",
        scan_id="scan_1",
        relative_path="src/PaymentProcessor.cs",
        language="C#",
    )

    proc_ent = next(e for e in norm.entities if e.name == "PaymentProcessor")
    assert "PaymentProcessor" in proc_ent.qualified_name


def test_golden_go_ast():
    parser = GoParser()
    code = (
        b"package logger\n\n"
        b"import \"fmt\"\n\n"
        b"type LogLevel int\n\n"
        b"func Info(msg string) {\n"
        b"    fmt.Println(msg)\n"
        b"}\n"
    )

    req = ParseRequest(
        file_id="golden_go",
        absolute_path="/src/logger.go",
        relative_path="src/logger.go",
        source_bytes=code,
        language="Go",
    )
    parse_res = parser.parse(req)
    assert parse_res.status.value == "success"

    norm = NormalizationEngine().normalize(
        parse_result=parse_res,
        parser_run_id="run_go",
        file_id="golden_go",
        scan_id="scan_1",
        relative_path="src/logger.go",
        language="Go",
    )

    info_ent = next(e for e in norm.entities if e.name == "Info")
    assert info_ent.qualified_name == "logger.Info"


def test_golden_cpp_ast():
    parser = CppParser()
    code = (
        b"#include <vector>\n\n"
        b"namespace Engine {\n"
        b"    class RenderPipeline {\n"
        b"    public:\n"
        b"        void Render();\n"
        b"    };\n"
        b"}\n"
    )

    req = ParseRequest(
        file_id="golden_cpp",
        absolute_path="/src/render.cpp",
        relative_path="src/render.cpp",
        source_bytes=code,
        language="C++",
    )
    parse_res = parser.parse(req)
    assert parse_res.status.value == "success"

    norm = NormalizationEngine().normalize(
        parse_result=parse_res,
        parser_run_id="run_cpp",
        file_id="golden_cpp",
        scan_id="scan_1",
        relative_path="src/render.cpp",
        language="C++",
    )

    names = [e.name for e in norm.entities]
    assert "RenderPipeline" in names
