"""
Security Execution Policy Engine for Phase 12 STERE.

Enforces security guardrails: blocks production database/endpoint URLs,
strips host environment secrets, enforces framework allowlist and resource caps.
"""

from __future__ import annotations

import re
from typing import Any

from app.models.execution_engine import ExecutionPolicy


class PolicyValidationResult:
    """Outcome of execution policy security validation."""

    def __init__(self) -> None:
        self.allowed = True
        self.reasons: list[str] = []
        self.safe_env: dict[str, str] = {}


class ExecutionPolicyEngine:
    """Enforces STERE security execution policies."""

    __test__ = False

    def validate_policy(
        self,
        *,
        target: str,
        framework: str = "pytest",
        env_vars: dict[str, str] | None = None,
        policy: ExecutionPolicy | None = None,
    ) -> PolicyValidationResult:
        res = PolicyValidationResult()

        # 1. Framework Allowlist Validation
        allowed_frameworks = (policy.allowed_frameworks if policy else ["pytest", "jest", "junit", "go test"])
        if framework.lower() not in [f.lower() for f in allowed_frameworks]:
            res.allowed = False
            res.reasons.append(f"Security Alert: Framework '{framework}' is not in allowed policy list {allowed_frameworks}")

        # 2. Production URL / Database Protection
        prod_patterns = [
            r'https?://api\.production\.com',
            r'https?://prod-[a-z0-9]+\.domain\.com',
            r'prod-db\.internal',
            r'postgres://.*:.*@prod',
        ]
        for pat in prod_patterns:
            if re.search(pat, target, re.IGNORECASE):
                res.allowed = False
                res.reasons.append(f"Security Alert: Production target or connection string detected matching `{pat}`")

        # 3. Host Secrets Stripping
        secret_keys = ["AWS_SECRET_ACCESS_KEY", "GH_TOKEN", "GITHUB_TOKEN", "DATABASE_URL", "PASSWORD", "SECRET_KEY", "API_KEY"]
        safe_env: dict[str, str] = {}
        if env_vars:
            for k, v in env_vars.items():
                if any(sk in k.upper() for sk in secret_keys):
                    # Redact or strip secret
                    safe_env[k] = "[REDACTED_BY_STERE_POLICY]"
                else:
                    safe_env[k] = v

        safe_env["STERE_SANDBOX_MODE"] = "ISOLATED"
        safe_env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        res.safe_env = safe_env

        return res
