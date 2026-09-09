"""
Unit tests for Phase 03 Symbol Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_03_provider import Phase03ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase03_provider_build_report():
    defn = PhaseRegistry.get_by_number(3)
    assert defn is not None, "Phase 03 definition must be registered"

    provider = Phase03ReportProvider(defn)
    report_data = provider.build_report("proj-test-03")

    assert report_data.phase_number == 3
    assert report_data.phase_id == "PHASE_03"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 03 specific data
    p_data = report_data.phase_specific_data
    assert "symbol_summary" in p_data
    assert "symbol_inventory" in p_data
    assert "reference_resolution" in p_data
    assert "scope_analysis" in p_data
    assert "inheritance_graph" in p_data
    assert "unresolved_references" in p_data


def test_phase03_json_generator():
    defn = PhaseRegistry.get_by_number(3)
    provider = Phase03ReportProvider(defn)
    report_data = provider.build_report("proj-test-03")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 3
    assert parsed["phase_id"] == "PHASE_03"
    assert parsed["completion"]["overall"] == 100.0
    assert "symbol_summary" in parsed["phase_specific_data"]


def test_phase03_html_generator():
    defn = PhaseRegistry.get_by_number(3)
    provider = Phase03ReportProvider(defn)
    report_data = provider.build_report("proj-test-03")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 03" in html_str
    assert "Symbol Intelligence Baseline" in html_str
    assert "Symbol Taxonomy Inventory" in html_str


def test_phase03_pdf_generator():
    defn = PhaseRegistry.get_by_number(3)
    provider = Phase03ReportProvider(defn)
    report_data = provider.build_report("proj-test-03")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase03_csv_generator():
    defn = PhaseRegistry.get_by_number(3)
    provider = Phase03ReportProvider(defn)
    report_data = provider.build_report("proj-test-03")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 03 Summary Report" in csv_str
    assert "SECTION: SYMBOL INVENTORY" in csv_str
    assert "SECTION: REFERENCE RESOLUTION" in csv_str
    assert "SECTION: SCOPE HIERARCHY" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
