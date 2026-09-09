"""
Unit tests for Phase 14 Intelligent Repair Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_14_provider import Phase14ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase14_provider_build_report():
    defn = PhaseRegistry.get_by_number(14)
    assert defn is not None, "Phase 14 definition must be registered"

    provider = Phase14ReportProvider(defn)
    report_data = provider.build_report("proj-test-14")

    assert report_data.phase_number == 14
    assert report_data.phase_id == "PHASE_14"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0

    # Verify Phase 14 specific data
    p_data = report_data.phase_specific_data
    assert "repair_summary" in p_data
    assert "repair_strategies" in p_data
    assert "patch_validations" in p_data
    assert "patch_risks" in p_data
    assert "review_audits" in p_data

    # Verify empirical repair intelligence metrics
    rs = p_data["repair_summary"]
    assert rs["total_repair_requests"] > 0
    assert rs["repair_candidates_generated"] > 0
    assert rs["patches_validated_count"] > 0
    assert rs["patches_approved_count"] > 0
    assert rs["verification_rate_pct"] == 100.0
    assert rs["zero_safety_violations"] is True

    strategies = p_data["repair_strategies"]
    assert len(strategies) > 0
    assert "strategy_name" in strategies[0]
    assert "target_symbol" in strategies[0]

    validations = p_data["patch_validations"]
    assert len(validations) > 0
    assert validations[0]["syntax_valid"] is True
    assert validations[0]["build_valid"] is True

    risks = p_data["patch_risks"]
    assert len(risks) > 0
    assert "risk_level" in risks[0]

    reviews = p_data["review_audits"]
    assert len(reviews) > 0
    assert reviews[0]["action"] == "APPROVED"


def test_phase14_json_generator():
    defn = PhaseRegistry.get_by_number(14)
    provider = Phase14ReportProvider(defn)
    report_data = provider.build_report("proj-test-14")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 14
    assert parsed["phase_id"] == "PHASE_14"
    assert parsed["completion"]["overall"] == 100.0
    assert "repair_summary" in parsed["phase_specific_data"]
    assert "repair_strategies" in parsed["phase_specific_data"]
    assert "review_audits" in parsed["phase_specific_data"]


def test_phase14_html_generator():
    defn = PhaseRegistry.get_by_number(14)
    provider = Phase14ReportProvider(defn)
    report_data = provider.build_report("proj-test-14")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 14" in html_str
    assert "Intelligent Repair Baseline Summary" in html_str
    assert "Repair Strategy &amp; Hypothesis Inventory" in html_str or "Repair Strategy & Hypothesis Inventory" in html_str
    assert "Patch Safety &amp; Multi-Stage Validation Audit" in html_str or "Patch Safety & Multi-Stage Validation Audit" in html_str
    assert "Human Review &amp; Rollback Audit Log" in html_str or "Human Review & Rollback Audit Log" in html_str


def test_phase14_pdf_generator():
    defn = PhaseRegistry.get_by_number(14)
    provider = Phase14ReportProvider(defn)
    report_data = provider.build_report("proj-test-14")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase14_csv_generator():
    defn = PhaseRegistry.get_by_number(14)
    provider = Phase14ReportProvider(defn)
    report_data = provider.build_report("proj-test-14")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 14 Summary Report" in csv_str
    assert "SECTION: INTELLIGENT REPAIR SUMMARY" in csv_str
    assert "SECTION: REPAIR STRATEGIES" in csv_str
    assert "SECTION: PATCH VALIDATION AUDIT" in csv_str
    assert "SECTION: PATCH RISK AND QUALITY" in csv_str
    assert "SECTION: REVIEW AND ROLLBACK AUDIT" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
