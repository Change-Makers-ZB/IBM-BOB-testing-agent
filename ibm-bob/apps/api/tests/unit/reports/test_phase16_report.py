"""
Unit tests for Phase 16 Release Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_16_provider import Phase16ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase16_provider_build_report():
    defn = PhaseRegistry.get_by_number(16)
    assert defn is not None, "Phase 16 definition must be registered"

    provider = Phase16ReportProvider(defn)
    report_data = provider.build_report("proj-test-16")

    assert report_data.phase_number == 16
    assert report_data.phase_id == "PHASE_16"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0

    # Verify Phase 16 specific data
    p_data = report_data.phase_specific_data
    assert "release_summary" in p_data
    assert "release_scope" in p_data
    assert "release_risk_factors" in p_data
    assert "quality_gates" in p_data
    assert "approvals" in p_data
    assert "waivers" in p_data
    assert "decision_details" in p_data

    # Verify empirical release intelligence metrics
    rel = p_data["release_summary"]
    assert rel["version"] == "v2.4.0-rc1"
    assert rel["overall_release_decision"] == "GO_WITH_CONDITIONS"
    assert rel["release_risk_score"] == 18.5
    assert rel["release_risk_level"] == "LOW"
    assert rel["required_approvals_received"] == "4 / 4"

    scope = p_data["release_scope"]
    assert scope["changed_files_count"] == 24
    assert scope["changed_symbols_count"] == 86

    factors = p_data["release_risk_factors"]
    assert len(factors) > 0
    assert "factor" in factors[0]

    gates = p_data["quality_gates"]
    assert len(gates) > 0
    assert gates[0]["status"] == "PASS"

    apps = p_data["approvals"]
    assert len(apps) == 4
    assert apps[0]["status"] == "APPROVED"

    wvs = p_data["waivers"]
    assert len(wvs) > 0
    assert "waiver_id" in wvs[0]

    dec = p_data["decision_details"]
    assert dec["decision"] == "GO_WITH_CONDITIONS"
    assert len(dec["release_conditions"]) > 0


def test_phase16_json_generator():
    defn = PhaseRegistry.get_by_number(16)
    provider = Phase16ReportProvider(defn)
    report_data = provider.build_report("proj-test-16")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 16
    assert parsed["phase_id"] == "PHASE_16"
    assert parsed["completion"]["overall"] == 100.0
    assert "release_summary" in parsed["phase_specific_data"]
    assert "release_scope" in parsed["phase_specific_data"]
    assert "quality_gates" in parsed["phase_specific_data"]


def test_phase16_html_generator():
    defn = PhaseRegistry.get_by_number(16)
    provider = Phase16ReportProvider(defn)
    report_data = provider.build_report("proj-test-16")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 16" in html_str
    assert "Release Intelligence Baseline Summary" in html_str
    assert "Release Scope &amp; Blast Radius Analysis" in html_str or "Release Scope & Blast Radius Analysis" in html_str
    assert "Multi-Factor Release Risk Breakdown" in html_str
    assert "Release Quality Gate Evaluation Audit" in html_str
    assert "Evidence-Backed Decision Rationale" in html_str


def test_phase16_pdf_generator():
    defn = PhaseRegistry.get_by_number(16)
    provider = Phase16ReportProvider(defn)
    report_data = provider.build_report("proj-test-16")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase16_csv_generator():
    defn = PhaseRegistry.get_by_number(16)
    provider = Phase16ReportProvider(defn)
    report_data = provider.build_report("proj-test-16")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 16 Summary Report" in csv_str
    assert "SECTION: RELEASE INTELLIGENCE SUMMARY" in csv_str
    assert "SECTION: RELEASE SCOPE AND IMPACT" in csv_str
    assert "SECTION: RELEASE RISK FACTORS" in csv_str
    assert "SECTION: RELEASE QUALITY GATES" in csv_str
    assert "SECTION: RELEASE APPROVALS" in csv_str
    assert "SECTION: ACTIVE RELEASE WAIVERS" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
