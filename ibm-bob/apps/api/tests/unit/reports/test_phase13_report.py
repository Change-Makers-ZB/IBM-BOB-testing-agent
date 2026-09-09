"""
Unit tests for Phase 13 Defect Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_13_provider import Phase13ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase13_provider_build_report():
    defn = PhaseRegistry.get_by_number(13)
    assert defn is not None, "Phase 13 definition must be registered"

    provider = Phase13ReportProvider(defn)
    report_data = provider.build_report("proj-test-13")

    assert report_data.phase_number == 13
    assert report_data.phase_id == "PHASE_13"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0

    # Verify Phase 13 specific data
    p_data = report_data.phase_specific_data
    assert "defect_summary" in p_data
    assert "root_causes" in p_data
    assert "failure_clusters" in p_data
    assert "regressions" in p_data
    assert "repair_candidates" in p_data

    # Verify empirical defect intelligence metrics
    ds = p_data["defect_summary"]
    assert ds["total_failures_ingested"] > 0
    assert ds["failure_clusters_count"] > 0
    assert ds["total_defects_triaged"] > 0
    assert ds["reproducibility_rate_pct"] == 100.0
    assert ds["graph_grounded_root_causes_count"] > 0
    assert ds["repair_candidates_generated_count"] > 0

    root_causes = p_data["root_causes"]
    assert len(root_causes) > 0
    assert "target_symbol" in root_causes[0]
    assert "hypothesis" in root_causes[0]

    clusters = p_data["failure_clusters"]
    assert len(clusters) > 0

    regressions = p_data["regressions"]
    assert len(regressions) > 0

    repairs = p_data["repair_candidates"]
    assert len(repairs) > 0


def test_phase13_json_generator():
    defn = PhaseRegistry.get_by_number(13)
    provider = Phase13ReportProvider(defn)
    report_data = provider.build_report("proj-test-13")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 13
    assert parsed["phase_id"] == "PHASE_13"
    assert parsed["completion"]["overall"] == 100.0
    assert "defect_summary" in parsed["phase_specific_data"]
    assert "root_causes" in parsed["phase_specific_data"]
    assert "repair_candidates" in parsed["phase_specific_data"]


def test_phase13_html_generator():
    defn = PhaseRegistry.get_by_number(13)
    provider = Phase13ReportProvider(defn)
    report_data = provider.build_report("proj-test-13")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 13" in html_str
    assert "Defect Intelligence Baseline Summary" in html_str
    assert "Graph-Grounded Root Cause Candidates" in html_str
    assert "Failure Cluster &amp; Call Path Analysis" in html_str or "Failure Cluster & Call Path Analysis" in html_str
    assert "Phase 14 Repair Candidate Handoff Inventory" in html_str


def test_phase13_pdf_generator():
    defn = PhaseRegistry.get_by_number(13)
    provider = Phase13ReportProvider(defn)
    report_data = provider.build_report("proj-test-13")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase13_csv_generator():
    defn = PhaseRegistry.get_by_number(13)
    provider = Phase13ReportProvider(defn)
    report_data = provider.build_report("proj-test-13")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 13 Summary Report" in csv_str
    assert "SECTION: DEFECT INTELLIGENCE SUMMARY" in csv_str
    assert "SECTION: ROOT CAUSE CANDIDATES" in csv_str
    assert "SECTION: FAILURE CLUSTERS" in csv_str
    assert "SECTION: REGRESSION OBSERVATIONS" in csv_str
    assert "SECTION: REPAIR CANDIDATES" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
