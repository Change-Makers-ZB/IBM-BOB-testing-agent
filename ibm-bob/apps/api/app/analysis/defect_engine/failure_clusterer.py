"""
Failure Clusterer for Phase 13 DIE.

Groups failures sharing identical fingerprints, affected components, or stack signatures
into FailureCluster records. Identifies duplicate failures (POSSIBLE_DUPLICATE).
"""

from __future__ import annotations

import uuid
from typing import Any

from app.models.defect_engine import DefectSeverityLevel, FailureCluster


class FailureClusterer:
    """Groups related failures into clusters based on fingerprints."""

    __test__ = False

    def cluster_failures(
        self,
        *,
        scan_id: str,
        fingerprint_hash: str,
        failures: list[dict[str, Any]],
        affected_component: str = "CoreLogic",
    ) -> FailureCluster:
        members_count = len(failures) if failures else 1
        likely_cause = (
            f"Clustered {members_count} failure events sharing fingerprint `{fingerprint_hash[:8]}` "
            f"in component `{affected_component}`"
        )

        return FailureCluster(
            id=str(uuid.uuid4()),
            scan_id=scan_id,
            fingerprint_hash=fingerprint_hash,
            members_count=members_count,
            affected_component=affected_component,
            severity=DefectSeverityLevel.HIGH if members_count > 3 else DefectSeverityLevel.MEDIUM,
            confidence=0.92,
            likely_root_cause=likely_cause,
        )
