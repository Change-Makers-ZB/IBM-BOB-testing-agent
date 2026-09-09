"""
Unit tests for Phase 01 Repository Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_01_provider import Phase01ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase01_provider_build_report():
    defn = PhaseRegistry.get_by_number(1)
    assert defn is not None, "Phase 01 definition must be registered"

    provider = Phase01ReportProvider(defn)
    report_data = provider.build_report("proj-test-01")

    assert report_data.phase_number == 1
    assert report_data.phase_id == "PHASE_01"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 6

    # Verify Phase 01 specific data
    p_data = report_data.phase_specific_data
    assert "statistics" in p_data
    assert "languages" in p_data
    assert "frameworks" in p_data
    assert "secret_findings" in p_data
    assert "entry_points" in p_data

    # Check secret redaction
    for sec in p_data["secret_findings"]:
        assert sec["status"] == "REDACTED"
        assert "REDACTED" in sec["value"] or "*" in sec["value"]


def test_phase01_json_generator():
    defn = PhaseRegistry.get_by_number(1)
    provider = Phase01ReportProvider(defn)
    report_data = provider.build_report("proj-test-01")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 1
    assert parsed["phase_id"] == "PHASE_01"
    assert parsed["completion"]["overall"] == 100.0
    assert "statistics" in parsed["phase_specific_data"]


def test_phase01_html_generator():
    defn = PhaseRegistry.get_by_number(1)
    provider = Phase01ReportProvider(defn)
    report_data = provider.build_report("proj-test-01")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 01: Repository Intelligence" in html_str
    assert "Polyglot Languages Breakdown" in html_str
    assert "Secret Safety &amp; Credentials Redaction Audit" in html_str or "Secret Safety & Credentials Redaction Audit" in html_str
    assert "REDACTED" in html_str


def test_phase01_pdf_generator():
    defn = PhaseRegistry.get_by_number(1)
    provider = Phase01ReportProvider(defn)
    report_data = provider.build_report("proj-test-01")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase01_csv_generator():
    defn = PhaseRegistry.get_by_number(1)
    provider = Phase01ReportProvider(defn)
    report_data = provider.build_report("proj-test-01")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 01 Summary Report" in csv_str
    assert "SECTION: REPOSITORY STATISTICS" in csv_str
    assert "SECTION: POLYGLOT LANGUAGES" in csv_str
    assert "SECTION: DETECTED FRAMEWORKS" in csv_str
    assert "SECTION: SECRET SAFETY & REDACTION" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
