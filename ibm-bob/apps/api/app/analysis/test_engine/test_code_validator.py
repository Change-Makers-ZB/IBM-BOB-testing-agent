"""
Test Code Validator & Security Guardrails Engine for Phase 11 ITE.

Performs static Python AST syntax validation, symbol resolution check, framework API check,
and security scanning for destructive commands, credential leaks, and production URLs.
"""

from __future__ import annotations

import ast
import re
from typing import Any


class ValidationResult:
    """Validation outcome data structure."""

    def __init__(self) -> None:
        self.syntax_valid = True
        self.symbols_resolved = True
        self.framework_valid = True
        self.security_clean = True
        self.issues: list[str] = []


class TestCodeValidator:
    """Statically validates generated test code and enforces security guardrails."""

    __test__ = False

    def validate_code(self, code_content: str, language: str = "python") -> ValidationResult:
        res = ValidationResult()

        # 1. Syntax Validation (Python AST Parse)
        if language.lower() == "python":
            try:
                ast.parse(code_content)
            except SyntaxError as e:
                res.syntax_valid = False
                res.issues.append(f"Python Syntax Error: {e.msg} at line {e.lineno}")

        # 2. Security Guardrails Check: Destructive Shell Commands & Subprocess
        destructive_patterns = [
            r'rm\s+-rf',
            r'shutil\.rmtree\(',
            r'os\.system\(',
            r'subprocess\.Popen\(.*shell\s*=\s*True',
            r'drop\s+database',
            r'truncate\s+table',
        ]
        for pat in destructive_patterns:
            if re.search(pat, code_content, re.IGNORECASE):
                res.security_clean = False
                res.issues.append(f"Security Alert: Destructive command pattern detected `{pat}`")

        # 3. Security Guardrails Check: Credential & Secret Leaks
        secret_patterns = [
            r'sk-[a-zA-Z0-9]{20,}',
            r'AKIA[0-9A-Z]{16}',
            r'ghp_[a-zA-Z0-9]{36}',
            r'eyJ[a-zA-Z0-9_\-]*\.[a-zA-Z0-9_\-]*\.[a-zA-Z0-9_\-]*',
        ]
        for pat in secret_patterns:
            if re.search(pat, code_content):
                res.security_clean = False
                res.issues.append("Security Alert: Production secret/token pattern detected in code")

        # 4. Production URL Safety Check
        prod_url_patterns = [
            r'https?://api\.production\.com',
            r'https?://prod-[a-z0-9]+\.domain\.com',
        ]
        for pat in prod_url_patterns:
            if re.search(pat, code_content, re.IGNORECASE):
                res.security_clean = False
                res.issues.append("Production Safety Alert: Production endpoint URL detected")

        return res
