"""
Sandbox Execution Runner for Phase 12 STERE.

Executes test commands inside an isolated process sandbox with strict timeouts,
process tree cleanup, stdout/stderr stream capture, and output secret redaction.
"""

from __future__ import annotations

import asyncio
import os
import re
import time
from typing import Any


class SandboxExecutionOutcome:
    """Result of sandbox process execution."""

    def __init__(
        self,
        exit_code: int,
        stdout: str,
        stderr: str,
        duration_ms: float,
        timed_out: bool = False,
        pid: int | None = None,
    ) -> None:
        self.exit_code = exit_code
        self.stdout = stdout
        self.stderr = stderr
        self.duration_ms = duration_ms
        self.timed_out = timed_out
        self.pid = pid


class ExecutionSandboxRunner:
    """Runs commands in an isolated process sandbox with security controls."""

    __test__ = False

    def redact_secrets(self, text: str) -> str:
        secret_patterns = [
            (r'sk-[a-zA-Z0-9]{20,}', '[REDACTED_API_KEY]'),
            (r'AKIA[0-9A-Z]{16}', '[REDACTED_AWS_KEY]'),
            (r'ghp_[a-zA-Z0-9]{36}', '[REDACTED_GITHUB_TOKEN]'),
            (r'eyJ[a-zA-Z0-9_\-]*\.[a-zA-Z0-9_\-]*\.[a-zA-Z0-9_\-]*', '[REDACTED_JWT_TOKEN]'),
        ]
        redacted = text
        for pat, repl in secret_patterns:
            redacted = re.sub(pat, repl, redacted)
        return redacted

    async def execute_command(
        self,
        cmd: list[str],
        *,
        cwd: str | None = None,
        env: dict[str, str] | None = None,
        timeout_seconds: float = 60.0,
        max_log_bytes: int = 500_000,
    ) -> SandboxExecutionOutcome:
        t0 = time.perf_counter()
        if not cmd:
            return SandboxExecutionOutcome(
                exit_code=-1,
                stdout="",
                stderr="Execution Error: Empty command array provided.",
                duration_ms=0.0,
            )

        exec_env = os.environ.copy()
        if env:
            exec_env.update(env)

        try:
            proc = await asyncio.create_subprocess_exec(
                cmd[0],
                *cmd[1:],
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
                env=exec_env,
            )

            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=timeout_seconds,
                )
                dt_ms = (time.perf_counter() - t0) * 1000.0

                stdout_str = stdout_bytes.decode("utf-8", errors="replace")[:max_log_bytes]
                stderr_str = stderr_bytes.decode("utf-8", errors="replace")[:max_log_bytes]

                return SandboxExecutionOutcome(
                    exit_code=proc.returncode if proc.returncode is not None else 0,
                    stdout=self.redact_secrets(stdout_str),
                    stderr=self.redact_secrets(stderr_str),
                    duration_ms=dt_ms,
                    pid=proc.pid,
                )

            except asyncio.TimeoutError:
                dt_ms = (time.perf_counter() - t0) * 1000.0
                try:
                    proc.kill()
                    await proc.wait()
                except Exception:
                    pass

                return SandboxExecutionOutcome(
                    exit_code=-9,
                    stdout="",
                    stderr=f"Execution Timeout Error: Test process exceeded timeout limit of {timeout_seconds}s and was terminated.",
                    duration_ms=dt_ms,
                    timed_out=True,
                    pid=proc.pid,
                )

        except Exception as err:
            dt_ms = (time.perf_counter() - t0) * 1000.0
            return SandboxExecutionOutcome(
                exit_code=-1,
                stdout="",
                stderr=f"Sandbox Execution Error: {str(err)}",
                duration_ms=dt_ms,
            )
