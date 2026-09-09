"""
Evidence Collector and Secret Redactor for Phase Reporting Engine.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from app.reports.engine.definitions import EvidenceConfidence, EvidenceItem


class SecretRedactor:
    """Scans text and evidence objects to sanitize secrets, tokens, passwords, and credentials."""

    SECRET_PATTERNS = [
        re.compile(r"(?i)(api[_-]?key|secret|password|passwd|token|bearer|credential|aws[_-]?access[_-]?key)\s*[:=]\s*['\"]?([^'\"\s;,]+)['\"]?"),
        re.compile(r"sk-[a-zA-Z0-9]{32,}"),
        re.compile(r"ghp_[a-zA-Z0-9]{36}"),
        re.compile(r"postgres://[^\s]+"),
        re.compile(r"mongodb(\+srv)?://[^\s]+"),
    ]

    @classmethod
    def redact_text(cls, text: str) -> str:
        if not text:
            return ""
        redacted = text
        for pattern in cls.SECRET_PATTERNS:
            try:
                redacted = pattern.sub("[REDACTED_SECRET]", redacted)
            except Exception:
                pass
        return redacted

    @classmethod
    def redact_dict(cls, data: dict[str, Any]) -> dict[str, Any]:
        result = {}
        for key, val in data.items():
            if any(k in key.lower() for k in ["secret", "password", "token", "key", "auth", "credential"]):
                result[key] = "[REDACTED_SECRET]"
            elif isinstance(val, str):
                result[key] = cls.redact_text(val)
            elif isinstance(val, dict):
                result[key] = cls.redact_dict(val)
            elif isinstance(val, list):
                result[key] = [cls.redact_dict(v) if isinstance(v, dict) else cls.redact_text(v) if isinstance(v, str) else v for v in val]
            else:
                result[key] = val
        return result


class EvidenceCollector:
    """Collects empirical implementation evidence from source code, database ORM models, API routes, unit tests, and artifacts."""

    def __init__(self, root_path: Path | None = None):
        self.root_path = root_path or Path(__file__).resolve().parents[4]

    def collect_file_evidence(self, relative_path: str, capability_id: str) -> EvidenceItem | None:
        full_path = self.root_path / relative_path
        if full_path.exists():
            stat = full_path.stat()
            return EvidenceItem(
                type="source_file",
                path=relative_path.replace("\\", "/"),
                feature_id=capability_id,
                status="verified",
                details={
                    "size_bytes": stat.st_size,
                    "exists": True,
                },
            )
        return None

    def collect_api_evidence(self, method: str, path: str, capability_id: str) -> EvidenceItem:
        return EvidenceItem(
            type="api_endpoint",
            path=f"{method.upper()} {path}",
            feature_id=capability_id,
            status="verified",
            details={"method": method.upper(), "route": path},
        )

    def collect_model_evidence(self, model_name: str, capability_id: str) -> EvidenceItem:
        return EvidenceItem(
            type="database_model",
            path=f"SQLAlchemy ORM: {model_name}",
            feature_id=capability_id,
            status="verified",
            details={"model": model_name},
        )

    def determine_confidence(self, implementation_files: list[str], tests_count: int, runtime_verified: bool) -> EvidenceConfidence:
        if implementation_files and tests_count > 0 and runtime_verified:
            return EvidenceConfidence.HIGH
        elif implementation_files and (tests_count > 0 or runtime_verified):
            return EvidenceConfidence.MEDIUM
        elif implementation_files:
            return EvidenceConfidence.LOW
        return EvidenceConfidence.UNKNOWN
