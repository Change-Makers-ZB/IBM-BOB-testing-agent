"""
Unit tests for Phase 10 QA Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_10_provider import Phase10ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase10_provider_build_report():
    defn = PhaseRegistry.get_by_number(10)
    assert defn is not None, "Phase 10 definition must be registered"

    provider = Phase10ReportProvider(defn)
    report_data = provider.build_report("proj-test-10")

    assert report_data.phase_number == 10
    assert report_data.phase_id == "PHASE_10"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 5

    # Verify Phase 10 specific data
    p_data = report_data.phase_specific_data
    assert "qa_summary" in p_data
    assert "qa_risks" in p_data
    assert "qa_gaps" in p_data
    assert "qa_requirements" in p_data

    # Verify empirical QA intelligence baseline metrics
    qs = p_data["qa_summary"]
    assert qs["total_testable_entities"] > 0
    assert qs["total_requirements"] > 0
    assert qs["total_tests"] > 0
    assert qs["total_gaps"] > 0
    assert qs["static_coverage_pct"] > 80.0

    risks = p_data["qa_risks"]
    assert len(risks) > 0

    gaps = p_data["qa_gaps"]
    assert len(gaps) > 0

    reqs = p_data["qa_requirements"]
    assert len(reqs) > 0


def test_phase10_json_generator():
    defn = PhaseRegistry.get_by_number(10)
    provider = Phase10ReportProvider(defn)
    report_data = provider.build_report("proj-test-10")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 10
    assert parsed["phase_id"] == "PHASE_10"
    assert parsed["completion"]["overall"] == 100.0
    assert "qa_summary" in parsed["phase_specific_data"]
    assert "qa_risks" in parsed["phase_specific_data"]
    assert "qa_gaps" in parsed["phase_specific_data"]


def test_phase10_html_generator():
    defn = PhaseRegistry.get_by_number(10)
    provider = Phase10ReportProvider(defn)
    report_data = provider.build_report("proj-test-10")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 10" in html_str
    assert "QA Intelligence Baseline" in html_str
    assert "14-Factor QA Risk Evaluator" in html_str
    assert "Test Gap Categorizer &amp; Missing Coverage" in html_str or "Test Gap Categorizer & Missing Coverage" in html_str
    assert "Requirement Traceability Catalog" in html_str


def test_phase10_pdf_generator():
    defn = PhaseRegistry.get_by_number(10)
    provider = Phase10ReportProvider(defn)
    report_data = provider.build_report("proj-test-10")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase10_csv_generator():
    defn = PhaseRegistry.get_by_number(10)
    provider = Phase10ReportProvider(defn)
    report_data = provider.build_report("proj-test-10")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 10 Summary Report" in csv_str
    assert "SECTION: QA INTELLIGENCE SUMMARY" in csv_str
    assert "SECTION: QA RISK EVALUATION" in csv_str
    assert "SECTION: TEST GAP AUDIT" in csv_str
    assert "SECTION: QA REQUIREMENTS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
