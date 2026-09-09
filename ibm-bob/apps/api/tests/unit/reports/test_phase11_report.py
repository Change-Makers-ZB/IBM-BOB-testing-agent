"""
Unit tests for Phase 11 Test Generation Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_11_provider import Phase11ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase11_provider_build_report():
    defn = PhaseRegistry.get_by_number(11)
    assert defn is not None, "Phase 11 definition must be registered"

    provider = Phase11ReportProvider(defn)
    report_data = provider.build_report("proj-test-11")

    assert report_data.phase_number == 11
    assert report_data.phase_id == "PHASE_11"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 6

    # Verify Phase 11 specific data
    p_data = report_data.phase_specific_data
    assert "test_generation_summary" in p_data
    assert "test_designs" in p_data
    assert "generated_artifacts" in p_data
    assert "synthetic_datasets" in p_data

    # Verify empirical test generation baseline metrics
    tg = p_data["test_generation_summary"]
    assert tg["total_artifacts_generated"] > 0
    assert tg["total_scenarios_generated"] > 0
    assert tg["syntax_validation_pass_rate_pct"] == 100.0
    assert tg["traceability_rate_pct"] > 90.0

    designs = p_data["test_designs"]
    assert len(designs) > 0

    artifacts = p_data["generated_artifacts"]
    assert len(artifacts) > 0

    datasets = p_data["synthetic_datasets"]
    assert len(datasets) > 0


def test_phase11_json_generator():
    defn = PhaseRegistry.get_by_number(11)
    provider = Phase11ReportProvider(defn)
    report_data = provider.build_report("proj-test-11")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 11
    assert parsed["phase_id"] == "PHASE_11"
    assert parsed["completion"]["overall"] == 100.0
    assert "test_generation_summary" in parsed["phase_specific_data"]
    assert "test_designs" in parsed["phase_specific_data"]
    assert "generated_artifacts" in parsed["phase_specific_data"]


def test_phase11_html_generator():
    defn = PhaseRegistry.get_by_number(11)
    provider = Phase11ReportProvider(defn)
    report_data = provider.build_report("proj-test-11")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 11" in html_str
    assert "Test Generation Intelligence Baseline" in html_str
    assert "Multi-Strategy Test Design Inventory" in html_str
    assert "Generated Executable Test Code Artifacts" in html_str
    assert "Synthetic Test Datasets &amp; Boundary Table" in html_str or "Synthetic Test Datasets & Boundary Table" in html_str


def test_phase11_pdf_generator():
    defn = PhaseRegistry.get_by_number(11)
    provider = Phase11ReportProvider(defn)
    report_data = provider.build_report("proj-test-11")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase11_csv_generator():
    defn = PhaseRegistry.get_by_number(11)
    provider = Phase11ReportProvider(defn)
    report_data = provider.build_report("proj-test-11")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 11 Summary Report" in csv_str
    assert "SECTION: TEST GENERATION SUMMARY" in csv_str
    assert "SECTION: TEST DESIGN STRATEGIES" in csv_str
    assert "SECTION: GENERATED TEST ARTIFACTS" in csv_str
    assert "SECTION: SYNTHETIC TEST DATASETS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
