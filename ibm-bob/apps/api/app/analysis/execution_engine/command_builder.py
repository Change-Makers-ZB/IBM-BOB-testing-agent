"""
Test Command Builder for Phase 12 STERE.

Builds safe array-based test execution commands for pytest, Jest, JUnit, Go test.
Prevents command injection, shell metacharacters, and arbitrary shell execution.
"""

from __future__ import annotations

import re


class CommandBuildResult:
    """Outcome of command building."""

    def __init__(self, command: list[str], is_safe: bool = True, error: str | None = None) -> None:
        self.command = command
        self.is_safe = is_safe
        self.error = error


class TestCommandBuilder:
    """Generates safe array-based test execution commands."""

    __test__ = False

    def build_command(
        self,
        *,
        target_path: str,
        framework: str = "pytest",
        coverage_enabled: bool = True,
    ) -> CommandBuildResult:
        # Check for command injection metacharacters
        injection_patterns = [r';', r'&&', r'\|\|', r'\|', r'`', r'\$\(', r'>', r'<']
        for pat in injection_patterns:
            if re.search(pat, target_path):
                return CommandBuildResult(
                    command=[],
                    is_safe=False,
                    error=f"Command Injection Security Violation: Target path contains illegal metacharacter pattern `{pat}`",
                )

        fw = framework.lower().strip()
        cmd: list[str] = []

        if fw == "pytest":
            cmd = ["python", "-m", "pytest", target_path, "-v", "--tb=short"]
            if coverage_enabled:
                cmd.extend(["--cov=app", "--cov-report=json"])
        elif fw == "jest":
            cmd = ["npx", "jest", target_path, "--json"]
            if coverage_enabled:
                cmd.append("--coverage")
        elif fw == "go test":
            cmd = ["go", "test", "-v", target_path]
            if coverage_enabled:
                cmd.append("-coverprofile=coverage.out")
        elif fw == "junit":
            cmd = ["mvn", "test", f"-Dtest={target_path}"]
        else:
            cmd = ["python", "-m", "pytest", target_path]

        return CommandBuildResult(command=cmd, is_safe=True)
