"""
JSON Report Generator for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

import json

from app.reports.engine.definitions import UniversalPhaseReportData
from app.reports.engine.evidence_collector import SecretRedactor


class JsonReportGenerator:
    """Generates standardized, versioned machine-readable JSON reports."""

    @classmethod
    def generate_json(cls, report_data: UniversalPhaseReportData) -> str:
        data_dict = report_data.model_dump()
        sanitized = SecretRedactor.redact_dict(data_dict)
        return json.dumps(sanitized, indent=2)
