"""
Unit and Integration Test Suite for Universal Phase Reporting Engine (IBM BOB).
"""

import json

from app.reports.engine.completion_calculator import CompletionCalculator
from app.reports.engine.definitions import (
    CapabilityStatus,
    StatusEnum,
    UniversalPhaseReportData,
)
from app.reports.engine.evidence_collector import SecretRedactor
from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_providers import PhaseReportProviderFactory
from app.reports.engine.registry import PhaseRegistry


def test_phase_registry_all_18_phases():
    """Verify all 18 phases are registered in PhaseRegistry."""
    all_phases = PhaseRegistry.list_all()
    assert len(all_phases) == 18, f"Expected 18 phases, found {len(all_phases)}"

    for i in range(1, 19):
        p_def = PhaseRegistry.get_by_number(i)
        assert p_def is not None, f"Phase {i} not found in registry"
        assert p_def.phase_number == i
        assert len(p_def.capabilities) > 0, f"Phase {i} has no defined capabilities"


def test_completion_calculator():
    """Test deterministic completion calculation logic."""
    caps = [
        CapabilityStatus(
            capability_id="cap1",
            name="Capability 1",
            status=StatusEnum.COMPLETED,
            required=True,
        ),
        CapabilityStatus(
            capability_id="cap2",
            name="Capability 2",
            status=StatusEnum.COMPLETED,
            required=True,
        ),
    ]

    scores = CompletionCalculator.calculate_scores(caps, testing_passed=True)
    assert scores.implementation == 100.0
    assert scores.overall == 100.0

    phase_status = CompletionCalculator.determine_phase_status(scores.overall)
    assert phase_status == StatusEnum.COMPLETED


def test_secret_redactor():
    """Test secret redaction for API keys, passwords, and tokens."""
    sensitive_text = "API_KEY=sk-1234567890abcdef1234567890abcdef and password='my_secret_pass'"
    redacted = SecretRedactor.redact_text(sensitive_text)
    assert "sk-1234567890abcdef1234567890abcdef" not in redacted
    assert "[REDACTED_SECRET]" in redacted

    sensitive_dict = {
        "api_key": "secret_key_val",
        "nested": {"password": "pass_val", "public_field": "hello"},
    }
    redacted_dict = SecretRedactor.redact_dict(sensitive_dict)
    assert redacted_dict["api_key"] == "[REDACTED_SECRET]"
    assert redacted_dict["nested"]["password"] == "[REDACTED_SECRET]"
    assert redacted_dict["nested"]["public_field"] == "hello"


def test_provider_factory_build_report():
    """Test building report data using PhaseReportProviderFactory for Phase 1 and Phase 18."""
    for p_num in [1, 5, 12, 18]:
        provider = PhaseReportProviderFactory.get_provider(p_num)
        rep = provider.build_report("proj_test_123")

        assert isinstance(rep, UniversalPhaseReportData)
        assert rep.phase_number == p_num
        assert rep.status == StatusEnum.COMPLETED
        assert rep.completion.overall == 100.0
        assert len(rep.capabilities) > 0
        assert len(rep.what_has_been_done) > 0


def test_json_report_generator():
    """Test JSON report generation."""
    provider = PhaseReportProviderFactory.get_provider(1)
    rep = provider.build_report("proj_test_123")
    json_output = JsonReportGenerator.generate_json(rep)

    assert isinstance(json_output, str)
    parsed = json.loads(json_output)
    assert parsed["phase_number"] == 1
    assert parsed["status"] == "COMPLETED"
    assert "capabilities" in parsed


def test_html_report_generator():
    """Test HTML report generation."""
    provider = PhaseReportProviderFactory.get_provider(1)
    rep = provider.build_report("proj_test_123")
    html_output = HtmlReportGenerator.generate_html(rep)

    assert isinstance(html_output, str)
    assert "<!DOCTYPE html>" in html_output
    assert "IBM BOB" in html_output
    assert f"Phase {rep.phase_number:02d}" in html_output
    assert "Executive Summary" in html_output


def test_pdf_report_generator():
    """Test PDF report generation."""
    provider = PhaseReportProviderFactory.get_provider(1)
    rep = provider.build_report("proj_test_123")
    pdf_bytes = PdfReportGenerator.generate_pdf(rep)

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 100
    assert pdf_bytes.startswith(b"%PDF") or len(pdf_bytes) > 200


def test_csv_report_generator():
    """Test CSV report generation across all tabular formats."""
    provider = PhaseReportProviderFactory.get_provider(1)
    rep = provider.build_report("proj_test_123")

    caps_csv = CsvReportGenerator.generate_capabilities_csv(rep)
    assert "Capability ID" in caps_csv

    apis_csv = CsvReportGenerator.generate_apis_csv(rep)
    assert "Method" in apis_csv

    arts_csv = CsvReportGenerator.generate_artifacts_csv(rep)
    assert "Artifact Name" in arts_csv

    comb_csv = CsvReportGenerator.generate_combined_csv(rep)
    assert "SECTION: CAPABILITIES" in comb_csv
