"""
Unit tests for Phase 12 Runtime Test Execution Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_12_provider import Phase12ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase12_provider_build_report():
    defn = PhaseRegistry.get_by_number(12)
    assert defn is not None, "Phase 12 definition must be registered"

    provider = Phase12ReportProvider(defn)
    report_data = provider.build_report("proj-test-12")

    assert report_data.phase_number == 12
    assert report_data.phase_id == "PHASE_12"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 12 specific data
    p_data = report_data.phase_specific_data
    assert "execution_summary" in p_data
    assert "safety_audit" in p_data
    assert "runtime_failures" in p_data
    assert "flaky_assessments" in p_data
    assert "coverage_summary" in p_data

    # Verify empirical runtime execution baseline metrics
    es = p_data["execution_summary"]
    assert es["total_tests_executed"] > 0
    assert es["passed_tests_count"] > 0
    assert es["pass_rate_pct"] > 90.0
    assert es["runtime_coverage_line_pct"] > 90.0

    safety = p_data["safety_audit"]
    assert len(safety) > 0

    failures = p_data["runtime_failures"]
    assert len(failures) > 0

    flaky = p_data["flaky_assessments"]
    assert len(flaky) > 0

    cov = p_data["coverage_summary"]
    assert len(cov) > 0


def test_phase12_json_generator():
    defn = PhaseRegistry.get_by_number(12)
    provider = Phase12ReportProvider(defn)
    report_data = provider.build_report("proj-test-12")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 12
    assert parsed["phase_id"] == "PHASE_12"
    assert parsed["completion"]["overall"] == 100.0
    assert "execution_summary" in parsed["phase_specific_data"]
    assert "safety_audit" in parsed["phase_specific_data"]
    assert "runtime_failures" in parsed["phase_specific_data"]


def test_phase12_html_generator():
    defn = PhaseRegistry.get_by_number(12)
    provider = Phase12ReportProvider(defn)
    report_data = provider.build_report("proj-test-12")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 12" in html_str
    assert "Runtime Test Execution Intelligence Baseline" in html_str
    assert "Process Sandbox &amp; Execution Safety Audit" in html_str or "Process Sandbox & Execution Safety Audit" in html_str
    assert "Runtime Failure Classification &amp; Observations" in html_str or "Runtime Failure Classification & Observations" in html_str
    assert "Flaky Test Assessment &amp; Attempt History" in html_str or "Flaky Test Assessment & Attempt History" in html_str


def test_phase12_pdf_generator():
    defn = PhaseRegistry.get_by_number(12)
    provider = Phase12ReportProvider(defn)
    report_data = provider.build_report("proj-test-12")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase12_csv_generator():
    defn = PhaseRegistry.get_by_number(12)
    provider = Phase12ReportProvider(defn)
    report_data = provider.build_report("proj-test-12")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 12 Summary Report" in csv_str
    assert "SECTION: RUNTIME EXECUTION SUMMARY" in csv_str
    assert "SECTION: EXECUTION SAFETY AUDIT" in csv_str
    assert "SECTION: RUNTIME FAILURES" in csv_str
    assert "SECTION: FLAKY TEST ASSESSMENTS" in csv_str
    assert "SECTION: RUNTIME COVERAGE" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
