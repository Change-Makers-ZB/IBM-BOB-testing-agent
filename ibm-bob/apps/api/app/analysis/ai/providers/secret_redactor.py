"""
Secret Redaction Module for Phase 9 ACRE.

Scans source code snippets and evidence text for sensitive credentials (API keys,
tokens, passwords, database URIs, private keys) and redacts them with `[REDACTED_SECRET]`
before transmitting context to external LLM providers.
"""

from __future__ import annotations

import re

SECRET_PATTERNS = [
    # Generic API Keys & Tokens
    r'(?i)(api[_-]?key|secret|token|auth[_-]?token|access[_-]?token|bearer)\s*[:=]\s*["\']([a-zA-Z0-9_\-\.]{12,})["\']',
    # AWS Access Keys & Secrets
    r'AKIA[0-9A-Z]{16}',
    r'(?i)aws[_-]?secret[_-]?access[_-]?key\s*[:=]\s*["\']([a-zA-Z0-9/+=]{40})["\']',
    # Private Keys
    r'-----BEGIN\s+(?:RSA|EC|DSA|OPENSSH)\s+PRIVATE\s+KEY-----[\s\S]*?-----END\s+(?:RSA|EC|DSA|OPENSSH)\s+PRIVATE\s+KEY-----',
    # DB Connection Strings with Passwords
    r'(?i)(postgres|mysql|mongodb|redis):\/\/[a-zA-Z0-9_-]+:([^@\s]+)@',
    # Generic Passwords
    r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']([^"\']{4,})["\']',
]


class SecretRedactor:
    """Detects and redacts sensitive credentials from evidence context."""

    def __init__(self, patterns: list[str] | None = None) -> None:
        self.compiled_patterns = [re.compile(p) for p in (patterns or SECRET_PATTERNS)]

    def redact(self, text: str | None) -> str:
        if not text:
            return ""

        redacted = text
        for pattern in self.compiled_patterns:
            # Replace secret matches with [REDACTED_SECRET]
            def _replace_match(m: re.Match) -> str:
                full_str = m.group(0)
                # If there are captured groups, replace only the secret group value
                if m.groups():
                    for group_val in m.groups():
                        if group_val and len(group_val) > 2 and group_val in full_str:
                            full_str = full_str.replace(group_val, "[REDACTED_SECRET]")
                    return full_str
                return "[REDACTED_SECRET]"

            redacted = pattern.sub(_replace_match, redacted)

        return redacted
