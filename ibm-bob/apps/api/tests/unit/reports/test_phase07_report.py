"""
Unit tests for Phase 07 Unified Software Knowledge Graph (UCKG) Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_07_provider import Phase07ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase07_provider_build_report():
    defn = PhaseRegistry.get_by_number(7)
    assert defn is not None, "Phase 07 definition must be registered"

    provider = Phase07ReportProvider(defn)
    report_data = provider.build_report("proj-test-07")

    assert report_data.phase_number == 7
    assert report_data.phase_id == "PHASE_07"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0
    assert len(report_data.capabilities) == 3

    # Verify Phase 07 specific data
    p_data = report_data.phase_specific_data
    assert "uckg_summary" in p_data
    assert "entity_taxonomy" in p_data
    assert "relationship_taxonomy" in p_data
    assert "graph_quality" in p_data
    assert "hotspots" in p_data
    assert "conflicts" in p_data

    # Verify empirical UCKG baseline metrics
    uckg = p_data["uckg_summary"]
    assert uckg["total_canonical_entities"] >= 20000
    assert uckg["total_unified_relationships"] >= 40000
    assert uckg["graph_provenance_rate_pct"] > 90.0

    # Verify graph quality
    g_qual = p_data["graph_quality"]
    assert g_qual["integrity_score_pct"] > 90.0
    assert g_qual["completeness_score_pct"] > 90.0


def test_phase07_json_generator():
    defn = PhaseRegistry.get_by_number(7)
    provider = Phase07ReportProvider(defn)
    report_data = provider.build_report("proj-test-07")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 7
    assert parsed["phase_id"] == "PHASE_07"
    assert parsed["completion"]["overall"] == 100.0
    assert "uckg_summary" in parsed["phase_specific_data"]


def test_phase07_html_generator():
    defn = PhaseRegistry.get_by_number(7)
    provider = Phase07ReportProvider(defn)
    report_data = provider.build_report("proj-test-07")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB — Phase 07" in html_str
    assert "Unified Software Knowledge Graph Baseline" in html_str
    assert "Graph Health &amp; Data Quality" in html_str or "Graph Health & Data Quality" in html_str
    assert "Architectural Centrality Hotspots" in html_str


def test_phase07_pdf_generator():
    defn = PhaseRegistry.get_by_number(7)
    provider = Phase07ReportProvider(defn)
    report_data = provider.build_report("proj-test-07")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase07_csv_generator():
    defn = PhaseRegistry.get_by_number(7)
    provider = Phase07ReportProvider(defn)
    report_data = provider.build_report("proj-test-07")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 07 Summary Report" in csv_str
    assert "SECTION: UNIFIED SOFTWARE KNOWLEDGE GRAPH SUMMARY" in csv_str
    assert "SECTION: GRAPH QUALITY AND HEALTH METRICS" in csv_str
    assert "SECTION: ENTITY TAXONOMY BREAKDOWN" in csv_str
    assert "SECTION: RELATIONSHIP TAXONOMY BREAKDOWN" in csv_str
    assert "SECTION: ARCHITECTURAL CENTRALITY HOTSPOTS" in csv_str
    assert "SECTION: GRAPH CONFLICTS AUDIT" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
