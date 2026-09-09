"""
Unit tests for Phase 17 Production Runtime Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_17_provider import Phase17ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase17_provider_build_report():
    defn = PhaseRegistry.get_by_number(17)
    assert defn is not None, "Phase 17 definition must be registered"

    provider = Phase17ReportProvider(defn)
    report_data = provider.build_report("proj-test-17")

    assert report_data.phase_number == 17
    assert report_data.phase_id == "PHASE_17"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0

    # Verify Phase 17 specific data
    p_data = report_data.phase_specific_data
    assert "runtime_summary" in p_data
    assert "health_scorecard" in p_data
    assert "error_clusters" in p_data
    assert "incidents" in p_data
    assert "post_release_verification" in p_data
    assert "runtime_recommendations" in p_data

    # Verify empirical production runtime metrics
    run = p_data["runtime_summary"]
    assert run["environment_name"] == "PRODUCTION-US-EAST"
    assert run["verification_status"] == "VERIFIED"
    assert run["overall_health_score"] == 96.5
    assert run["runtime_risk_score"] == 12.0
    assert run["runtime_risk_level"] == "LOW"
    assert run["telemetry_events_ingested"] == 1420500

    card = p_data["health_scorecard"]
    assert len(card) == 10
    assert card[0]["status"] == "HEALTHY"

    clusters = p_data["error_clusters"]
    assert len(clusters) > 0
    assert clusters[0]["mapped_symbol"] == "PaymentGateway.charge"

    incidents = p_data["incidents"]
    assert len(incidents) > 0
    assert incidents[0]["severity"] == "S3"

    verifications = p_data["post_release_verification"]
    assert len(verifications) > 0
    assert verifications[0]["status"] == "VERIFIED_PASS"


def test_phase17_json_generator():
    defn = PhaseRegistry.get_by_number(17)
    provider = Phase17ReportProvider(defn)
    report_data = provider.build_report("proj-test-17")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 17
    assert parsed["phase_id"] == "PHASE_17"
    assert parsed["completion"]["overall"] == 100.0
    assert "runtime_summary" in parsed["phase_specific_data"]
    assert "health_scorecard" in parsed["phase_specific_data"]
    assert "error_clusters" in parsed["phase_specific_data"]


def test_phase17_html_generator():
    defn = PhaseRegistry.get_by_number(17)
    provider = Phase17ReportProvider(defn)
    report_data = provider.build_report("proj-test-17")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 17" in html_str
    assert "Production Runtime Baseline Summary" in html_str
    assert "10-Dimension Production Health Scorecard" in html_str
    assert "Runtime Error Clusters &amp; Symbol Mapping" in html_str or "Runtime Error Clusters & Symbol Mapping" in html_str
    assert "Runtime Incident Correlation Audit" in html_str
    assert "Post-Release Verification Audit" in html_str


def test_phase17_pdf_generator():
    defn = PhaseRegistry.get_by_number(17)
    provider = Phase17ReportProvider(defn)
    report_data = provider.build_report("proj-test-17")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase17_csv_generator():
    defn = PhaseRegistry.get_by_number(17)
    provider = Phase17ReportProvider(defn)
    report_data = provider.build_report("proj-test-17")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 17 Summary Report" in csv_str
    assert "SECTION: PRODUCTION RUNTIME SUMMARY" in csv_str
    assert "SECTION: PRODUCTION HEALTH SCORECARD" in csv_str
    assert "SECTION: RUNTIME ERROR CLUSTERS" in csv_str
    assert "SECTION: RUNTIME INCIDENTS" in csv_str
    assert "SECTION: POST RELEASE VERIFICATION" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
