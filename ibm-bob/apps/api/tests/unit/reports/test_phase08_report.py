"""
Unit tests for Phase 08 Logic Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_08_provider import Phase08ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase08_provider_build_report():
    defn = PhaseRegistry.get_by_number(8)
    assert defn is not None, "Phase 08 definition must be registered"

    provider = Phase08ReportProvider(defn)
    report_data = provider.build_report("proj-test-08")

    assert report_data.phase_number == 8
    assert report_data.phase_id == "PHASE_08"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 3

    # Verify Phase 08 specific data
    p_data = report_data.phase_specific_data
    assert "logic_summary" in p_data
    assert "rules" in p_data
    assert "decisions" in p_data
    assert "policies" in p_data
    assert "state_transitions" in p_data
    assert "workflows" in p_data
    assert "conflicts" in p_data
    assert "logic_smells" in p_data

    # Verify empirical logic baseline metrics
    ls = p_data["logic_summary"]
    assert ls["total_rules"] > 0
    assert ls["total_decisions"] > 0
    assert ls["resolution_rate_pct"] > 90.0


def test_phase08_json_generator():
    defn = PhaseRegistry.get_by_number(8)
    provider = Phase08ReportProvider(defn)
    report_data = provider.build_report("proj-test-08")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 8
    assert parsed["phase_id"] == "PHASE_08"
    assert parsed["completion"]["overall"] == 100.0
    assert "logic_summary" in parsed["phase_specific_data"]


def test_phase08_html_generator():
    defn = PhaseRegistry.get_by_number(8)
    provider = Phase08ReportProvider(defn)
    report_data = provider.build_report("proj-test-08")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 08" in html_str
    assert "Logic Intelligence Baseline" in html_str
    assert "Extracted Logic Rules &amp; Predicates" in html_str or "Extracted Logic Rules & Predicates" in html_str
    assert "Logic Conflicts &amp; Diagnostics Audit" in html_str or "Logic Conflicts & Diagnostics Audit" in html_str


def test_phase08_pdf_generator():
    defn = PhaseRegistry.get_by_number(8)
    provider = Phase08ReportProvider(defn)
    report_data = provider.build_report("proj-test-08")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase08_csv_generator():
    defn = PhaseRegistry.get_by_number(8)
    provider = Phase08ReportProvider(defn)
    report_data = provider.build_report("proj-test-08")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 08 Summary Report" in csv_str
    assert "SECTION: LOGIC INTELLIGENCE SUMMARY" in csv_str
    assert "SECTION: LOGIC RULES" in csv_str
    assert "SECTION: DECISIONS AND DECISION TABLES" in csv_str
    assert "SECTION: AUTHORIZATION POLICIES" in csv_str
    assert "SECTION: STATE TRANSITIONS" in csv_str
    assert "SECTION: LOGIC CONFLICTS AUDIT" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
