"""
Unit tests for Phase 09 AI Software Reasoning Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_09_provider import Phase09ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase09_provider_build_report():
    defn = PhaseRegistry.get_by_number(9)
    assert defn is not None, "Phase 09 definition must be registered"

    provider = Phase09ReportProvider(defn)
    report_data = provider.build_report("proj-test-09")

    assert report_data.phase_number == 9
    assert report_data.phase_id == "PHASE_09"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 4

    # Verify Phase 09 specific data
    p_data = report_data.phase_specific_data
    assert "reasoning_summary" in p_data
    assert "retrieval_metrics" in p_data
    assert "claim_validation_audit" in p_data
    assert "sample_reasoning_traces" in p_data

    # Verify empirical AI reasoning baseline metrics
    rs = p_data["reasoning_summary"]
    assert rs["total_queries_evaluated"] > 0
    assert rs["citation_binding_rate_pct"] > 90.0

    ret = p_data["retrieval_metrics"]
    assert ret["hybrid_ranking_precision_pct"] > 90.0
    assert ret["hybrid_ranking_recall_pct"] > 90.0

    claims = p_data["claim_validation_audit"]
    assert len(claims) > 0


def test_phase09_json_generator():
    defn = PhaseRegistry.get_by_number(9)
    provider = Phase09ReportProvider(defn)
    report_data = provider.build_report("proj-test-09")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 9
    assert parsed["phase_id"] == "PHASE_09"
    assert parsed["completion"]["overall"] == 100.0
    assert "reasoning_summary" in parsed["phase_specific_data"]
    assert "retrieval_metrics" in parsed["phase_specific_data"]
    assert "claim_validation_audit" in parsed["phase_specific_data"]


def test_phase09_html_generator():
    defn = PhaseRegistry.get_by_number(9)
    provider = Phase09ReportProvider(defn)
    report_data = provider.build_report("proj-test-09")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 09" in html_str
    assert "AI Software Reasoning Baseline" in html_str
    assert "Graph-RAG Retrieval &amp; Evidence Bundling" in html_str or "Graph-RAG Retrieval & Evidence Bundling" in html_str
    assert "Claim Validation &amp; Zero-Hallucination Audit" in html_str or "Claim Validation & Zero-Hallucination Audit" in html_str


def test_phase09_pdf_generator():
    defn = PhaseRegistry.get_by_number(9)
    provider = Phase09ReportProvider(defn)
    report_data = provider.build_report("proj-test-09")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase09_csv_generator():
    defn = PhaseRegistry.get_by_number(9)
    provider = Phase09ReportProvider(defn)
    report_data = provider.build_report("proj-test-09")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 09 Summary Report" in csv_str
    assert "SECTION: AI SOFTWARE REASONING SUMMARY" in csv_str
    assert "SECTION: GRAPH-RAG RETRIEVAL METRICS" in csv_str
    assert "SECTION: CLAIM VALIDATION AUDIT" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
