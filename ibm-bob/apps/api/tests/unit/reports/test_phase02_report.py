"""
Unit tests for Phase 02 AST Structural Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_02_provider import Phase02ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase02_provider_build_report():
    defn = PhaseRegistry.get_by_number(2)
    assert defn is not None, "Phase 02 definition must be registered"

    provider = Phase02ReportProvider(defn)
    report_data = provider.build_report("proj-test-02")

    assert report_data.phase_number == 2
    assert report_data.phase_id == "PHASE_02"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 02 specific data
    p_data = report_data.phase_specific_data
    assert "parsing_summary" in p_data
    assert "parser_inventory" in p_data
    assert "structural_stats" in p_data
    assert "extracted_classes" in p_data
    assert "parse_errors" in p_data


def test_phase02_json_generator():
    defn = PhaseRegistry.get_by_number(2)
    provider = Phase02ReportProvider(defn)
    report_data = provider.build_report("proj-test-02")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 2
    assert parsed["phase_id"] == "PHASE_02"
    assert parsed["completion"]["overall"] == 100.0
    assert "structural_stats" in parsed["phase_specific_data"]


def test_phase02_html_generator():
    defn = PhaseRegistry.get_by_number(2)
    provider = Phase02ReportProvider(defn)
    report_data = provider.build_report("proj-test-02")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 02: AST/CST Structural Intelligence" in html_str
    assert "AST/CST Parsing Summary" in html_str
    assert "Pluggable Parser Registry" in html_str


def test_phase02_pdf_generator():
    defn = PhaseRegistry.get_by_number(2)
    provider = Phase02ReportProvider(defn)
    report_data = provider.build_report("proj-test-02")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase02_csv_generator():
    defn = PhaseRegistry.get_by_number(2)
    provider = Phase02ReportProvider(defn)
    report_data = provider.build_report("proj-test-02")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 02 Summary Report" in csv_str
    assert "SECTION: PARSING SUMMARY" in csv_str
    assert "SECTION: PARSER INVENTORY" in csv_str
    assert "SECTION: STRUCTURAL AST INVENTORY" in csv_str
    assert "SECTION: EXTRACTED CLASSES" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
