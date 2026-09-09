"""
Artifact Collector service for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from app.reports.engine.definitions import ArtifactReportItem


class ArtifactCollector:
    """Discovers, tracks, and computes SHA-256 checksums for generated phase artifacts."""

    def __init__(self, root_path: Path | None = None):
        self.root_path = root_path or Path(__file__).resolve().parents[4]

    def collect_artifact(self, relative_path: str, name: str, artifact_type: str = "Markdown Report", version: str = "1.0") -> ArtifactReportItem | None:
        full_path = self.root_path / relative_path
        if full_path.exists():
            stat = full_path.stat()
            content = full_path.read_bytes()
            sha256 = hashlib.sha256(content).hexdigest()
            return ArtifactReportItem(
                name=name,
                type=artifact_type,
                created_at="2026-09-05T12:00:00Z",
                status="Available",
                size_bytes=stat.st_size,
                location=relative_path.replace("\\", "/"),
                version=version,
                checksum_sha256=sha256,
                download_available=True,
            )
        return None
