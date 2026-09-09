"""
Base PhaseReportProvider interface for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from app.reports.engine.definitions import PhaseDefinition, UniversalPhaseReportData


class PhaseReportProvider(ABC):
    """Abstract base class for phase-specific report evidence providers."""

    def __init__(self, definition: PhaseDefinition):
        self.definition = definition

    @abstractmethod
    def build_report(
        self,
        project_id: str,
        scan_id: str | None = None,
        source_revision: str = "main",
    ) -> UniversalPhaseReportData:
        """Build and return empirical UniversalPhaseReportData for this phase."""
        pass
