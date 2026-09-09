"""
Unit tests for Phase 15 Continuous Quality Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_15_provider import Phase15ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase15_provider_build_report():
    defn = PhaseRegistry.get_by_number(15)
    assert defn is not None, "Phase 15 definition must be registered"

    provider = Phase15ReportProvider(defn)
    report_data = provider.build_report("proj-test-15")

    assert report_data.phase_number == 15
    assert report_data.phase_id == "PHASE_15"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0

    # Verify Phase 15 specific data
    p_data = report_data.phase_specific_data
    assert "quality_summary" in p_data
    assert "quality_scorecard" in p_data
    assert "gate_evaluations" in p_data
    assert "quality_hotspots" in p_data
    assert "quality_recommendations" in p_data

    # Verify empirical continuous quality metrics
    qs = p_data["quality_summary"]
    assert qs["total_change_events_ingested"] > 0
    assert qs["quality_pipelines_executed"] > 0
    assert qs["overall_quality_score"] == 94.2
    assert qs["overall_gate_decision"] == "PASS"
    assert qs["gates_passed_count"] > 0

    scorecard = p_data["quality_scorecard"]
    assert len(scorecard) > 0
    assert "dimension" in scorecard[0]
    assert "score" in scorecard[0]

    gates = p_data["gate_evaluations"]
    assert len(gates) > 0
    assert gates[0]["decision"] == "PASS"

    hotspots = p_data["quality_hotspots"]
    assert len(hotspots) > 0
    assert "component_name" in hotspots[0]

    recs = p_data["quality_recommendations"]
    assert len(recs) > 0
    assert "target_component" in recs[0]


def test_phase15_json_generator():
    defn = PhaseRegistry.get_by_number(15)
    provider = Phase15ReportProvider(defn)
    report_data = provider.build_report("proj-test-15")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 15
    assert parsed["phase_id"] == "PHASE_15"
    assert parsed["completion"]["overall"] == 100.0
    assert "quality_summary" in parsed["phase_specific_data"]
    assert "quality_scorecard" in parsed["phase_specific_data"]
    assert "gate_evaluations" in parsed["phase_specific_data"]


def test_phase15_html_generator():
    defn = PhaseRegistry.get_by_number(15)
    provider = Phase15ReportProvider(defn)
    report_data = provider.build_report("proj-test-15")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 15" in html_str
    assert "Continuous Quality Intelligence Baseline Summary" in html_str
    assert "Quality Dimension Scorecard &amp; Trends" in html_str or "Quality Dimension Scorecard & Trends" in html_str
    assert "Quality Gate Evaluation Audit" in html_str
    assert "Actionable Quality Recommendations" in html_str


def test_phase15_pdf_generator():
    defn = PhaseRegistry.get_by_number(15)
    provider = Phase15ReportProvider(defn)
    report_data = provider.build_report("proj-test-15")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase15_csv_generator():
    defn = PhaseRegistry.get_by_number(15)
    provider = Phase15ReportProvider(defn)
    report_data = provider.build_report("proj-test-15")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 15 Summary Report" in csv_str
    assert "SECTION: CONTINUOUS QUALITY SUMMARY" in csv_str
    assert "SECTION: QUALITY SCORECARD AND TRENDS" in csv_str
    assert "SECTION: QUALITY GATE EVALUATIONS" in csv_str
    assert "SECTION: QUALITY REGRESSIONS AND HOTSPOTS" in csv_str
    assert "SECTION: QUALITY RECOMMENDATIONS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
