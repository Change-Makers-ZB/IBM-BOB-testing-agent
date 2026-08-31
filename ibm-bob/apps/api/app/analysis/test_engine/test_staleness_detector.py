"""
Test Staleness Detector for Phase 11 ITE.

Tracks evidence provenance fingerprints and identifies stale or invalidated test artifacts.
"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from app.models.test_engine import TestArtifact, TestStalenessRecord, TestStalenessStatus


class TestStalenessDetector:
    """Detects test staleness based on evidence provenance fingerprinting."""

    __test__ = False

    def compute_fingerprint(self, target_name: str, code_content: str) -> str:
        data = f"{target_name}:{code_content}"
        return hashlib.sha256(data.encode("utf-8")).hexdigest()[:32]

    def check_staleness(
        self,
        scan_id: str,
        artifact: TestArtifact,
        current_target_code: str,
    ) -> TestStalenessRecord:
        new_fp = self.compute_fingerprint(artifact.target_symbol or "", current_target_code)
        old_fp = artifact.evidence_fingerprint or new_fp

        is_stale = new_fp != old_fp
        status = TestStalenessStatus.STALE if is_stale else TestStalenessStatus.CURRENT

        reason = (
            f"Target symbol `{artifact.target_symbol}` implementation fingerprint changed from {old_fp[:8]} to {new_fp[:8]}"
            if is_stale
            else "Target symbol implementation is unchanged."
        )

        return TestStalenessRecord(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            artifact_id=artifact.id,
            staleness_status=status,
            previous_fingerprint=old_fp,
            current_fingerprint=new_fp,
            reason=reason,
        )
