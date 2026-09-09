"""
Unit tests for Phase 05 Control Flow Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_05_provider import Phase05ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase05_provider_build_report():
    defn = PhaseRegistry.get_by_number(5)
    assert defn is not None, "Phase 05 definition must be registered"

    provider = Phase05ReportProvider(defn)
    report_data = provider.build_report("proj-test-05")

    assert report_data.phase_number == 5
    assert report_data.phase_id == "PHASE_05"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 05 specific data
    p_data = report_data.phase_specific_data
    assert "cfg_summary" in p_data
    assert "complexity_metrics" in p_data
    assert "complexity_hotspots" in p_data
    assert "unreachable_code_blocks" in p_data


def test_phase05_json_generator():
    defn = PhaseRegistry.get_by_number(5)
    provider = Phase05ReportProvider(defn)
    report_data = provider.build_report("proj-test-05")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 5
    assert parsed["phase_id"] == "PHASE_05"
    assert parsed["completion"]["overall"] == 100.0
    assert "cfg_summary" in parsed["phase_specific_data"]


def test_phase05_html_generator():
    defn = PhaseRegistry.get_by_number(5)
    provider = Phase05ReportProvider(defn)
    report_data = provider.build_report("proj-test-05")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 05" in html_str
    assert "Control Flow Intelligence Baseline" in html_str
    assert "Complexity &amp; Risk Metrics" in html_str or "Complexity & Risk Metrics" in html_str


def test_phase05_pdf_generator():
    defn = PhaseRegistry.get_by_number(5)
    provider = Phase05ReportProvider(defn)
    report_data = provider.build_report("proj-test-05")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase05_csv_generator():
    defn = PhaseRegistry.get_by_number(5)
    provider = Phase05ReportProvider(defn)
    report_data = provider.build_report("proj-test-05")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 05 Summary Report" in csv_str
    assert "SECTION: CONTROL FLOW GRAPH SUMMARY" in csv_str
    assert "SECTION: COMPLEXITY AND RISK METRICS" in csv_str
    assert "SECTION: CYCLOMATIC COMPLEXITY HOTSPOTS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
