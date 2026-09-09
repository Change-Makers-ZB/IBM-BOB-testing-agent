"""
Unit tests for Phase 04 Call Graph Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_04_provider import Phase04ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase04_provider_build_report():
    defn = PhaseRegistry.get_by_number(4)
    assert defn is not None, "Phase 04 definition must be registered"

    provider = Phase04ReportProvider(defn)
    report_data = provider.build_report("proj-test-04")

    assert report_data.phase_number == 4
    assert report_data.phase_id == "PHASE_04"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 04 specific data
    p_data = report_data.phase_specific_data
    assert "call_graph_summary" in p_data
    assert "graph_topology" in p_data
    assert "resolution_metrics" in p_data
    assert "call_hotspots" in p_data
    assert "unresolved_calls" in p_data
    assert "cycles" in p_data


def test_phase04_json_generator():
    defn = PhaseRegistry.get_by_number(4)
    provider = Phase04ReportProvider(defn)
    report_data = provider.build_report("proj-test-04")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 4
    assert parsed["phase_id"] == "PHASE_04"
    assert parsed["completion"]["overall"] == 100.0
    assert "call_graph_summary" in parsed["phase_specific_data"]


def test_phase04_html_generator():
    defn = PhaseRegistry.get_by_number(4)
    provider = Phase04ReportProvider(defn)
    report_data = provider.build_report("proj-test-04")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 04" in html_str
    assert "Call Graph Intelligence Baseline" in html_str
    assert "Graph Topology &amp; Call Metrics" in html_str or "Graph Topology & Call Metrics" in html_str


def test_phase04_pdf_generator():
    defn = PhaseRegistry.get_by_number(4)
    provider = Phase04ReportProvider(defn)
    report_data = provider.build_report("proj-test-04")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase04_csv_generator():
    defn = PhaseRegistry.get_by_number(4)
    provider = Phase04ReportProvider(defn)
    report_data = provider.build_report("proj-test-04")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 04 Summary Report" in csv_str
    assert "SECTION: CALL GRAPH SUMMARY" in csv_str
    assert "SECTION: GRAPH TOPOLOGY AND METRICS" in csv_str
    assert "SECTION: CALL HOTSPOTS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
