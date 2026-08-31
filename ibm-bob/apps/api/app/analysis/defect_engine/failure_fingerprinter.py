"""
Failure Fingerprinter for Phase 13 DIE.

Normalizes stack traces by stripping memory addresses, line numbers, dynamic timestamps,
and temporary file paths to compute deterministic sha256 failure fingerprints.
"""

from __future__ import annotations

import hashlib
import re
import uuid

from app.models.defect_engine import FailureFingerprint


class FailureFingerprinter:
    """Normalizes stack traces and creates deterministic failure fingerprints."""

    __test__ = False

    def normalize_stack_trace(self, stack_trace: str) -> str:
        if not stack_trace:
            return "EmptyStackTrace"

        normalized = stack_trace
        # Strip memory addresses
        normalized = re.sub(r'0x[0-9a-fA-F]+', '0xADDR', normalized)
        # Strip line numbers in trace
        normalized = re.sub(r'line \d+', 'line N', normalized)
        normalized = re.sub(r':\d+:', ':N:', normalized)
        # Strip dynamic timestamps
        normalized = re.sub(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}', 'TIMESTAMP', normalized)
        # Strip temporary windows/unix paths
        normalized = re.sub(r'[A-Za-z]:\\[^\s:]+', 'FILE_PATH', normalized)
        normalized = re.sub(r'/[^\s:]+/[^\s:]+', 'FILE_PATH', normalized)

        return normalized.strip()

    def generate_fingerprint(
        self,
        *,
        scan_id: str,
        exception_type: str = "AssertionError",
        stack_trace: str | None = None,
    ) -> FailureFingerprint:
        norm_stack = self.normalize_stack_trace(stack_trace or exception_type)
        raw_signature = f"{exception_type}:{norm_stack[:500]}"
        fp_hash = hashlib.sha256(raw_signature.encode("utf-8")).hexdigest()

        return FailureFingerprint(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            fingerprint_hash=fp_hash,
            exception_type=exception_type,
            normalized_stack=norm_stack,
        )
