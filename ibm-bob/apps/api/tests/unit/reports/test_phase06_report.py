"""
Unit tests for Phase 06 Data Flow Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_06_provider import Phase06ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase06_provider_build_report():
    defn = PhaseRegistry.get_by_number(6)
    assert defn is not None, "Phase 06 definition must be registered"

    provider = Phase06ReportProvider(defn)
    report_data = provider.build_report("proj-test-06")

    assert report_data.phase_number == 6
    assert report_data.phase_id == "PHASE_06"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 06 specific data
    p_data = report_data.phase_specific_data
    assert "data_flow_summary" in p_data
    assert "def_use_metrics" in p_data
    assert "source_sink_metrics" in p_data
    assert "sensitive_flows" in p_data
    assert "data_hotspots" in p_data

    # Verify secret redaction
    for flow in p_data["sensitive_flows"]:
        assert flow["redact_status"] == "[REDACTED]"


def test_phase06_json_generator():
    defn = PhaseRegistry.get_by_number(6)
    provider = Phase06ReportProvider(defn)
    report_data = provider.build_report("proj-test-06")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 6
    assert parsed["phase_id"] == "PHASE_06"
    assert parsed["completion"]["overall"] == 100.0
    assert "data_flow_summary" in parsed["phase_specific_data"]


def test_phase06_html_generator():
    defn = PhaseRegistry.get_by_number(6)
    provider = Phase06ReportProvider(defn)
    report_data = provider.build_report("proj-test-06")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 06" in html_str
    assert "Data Flow Intelligence Baseline" in html_str
    assert "Sensitive Data Flow &amp; Secret Redaction Audit" in html_str or "Sensitive Data Flow & Secret Redaction Audit" in html_str


def test_phase06_pdf_generator():
    defn = PhaseRegistry.get_by_number(6)
    provider = Phase06ReportProvider(defn)
    report_data = provider.build_report("proj-test-06")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase06_csv_generator():
    defn = PhaseRegistry.get_by_number(6)
    provider = Phase06ReportProvider(defn)
    report_data = provider.build_report("proj-test-06")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 06 Summary Report" in csv_str
    assert "SECTION: DATA FLOW SUMMARY" in csv_str
    assert "SECTION: DEFINITIONS AND USES" in csv_str
    assert "SECTION: SENSITIVE DATA FLOWS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
