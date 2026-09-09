"""
Unit tests for Phase 18 Predictive Quality Intelligence Report Provider and Multi-Format Generators.
"""

import json

from app.reports.engine.generators.csv_generator import CsvReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.providers.phase_18_provider import Phase18ReportProvider
from app.reports.engine.registry import PhaseRegistry


def test_phase18_provider_build_report():
    defn = PhaseRegistry.get_by_number(18)
    assert defn is not None, "Phase 18 definition must be registered"

    provider = Phase18ReportProvider(defn)
    report_data = provider.build_report("proj-test-18")

    assert report_data.phase_number == 18
    assert report_data.phase_id == "PHASE_18"
    assert report_data.status == "COMPLETED"
    assert report_data.completion.overall == 100.0

    # Verify Phase 18 specific data
    p_data = report_data.phase_specific_data
    assert "predictive_summary" in p_data
    assert "defect_predictions" in p_data
    assert "regression_predictions" in p_data
    assert "predictive_hotspots" in p_data
    assert "predictive_test_priorities" in p_data
    assert "model_health" in p_data
    assert "preventive_recommendations" in p_data

    # Verify empirical predictive quality metrics
    pred = p_data["predictive_summary"]
    assert pred["overall_predictive_risk_score"] == 14.5
    assert pred["overall_predictive_risk_level"] == "LOW"
    assert pred["model_confidence"] == "HIGH"
    assert pred["active_model_id"] == "MOD-DEFECT-RF-V2"
    assert pred["active_model_version"] == "v2.1.0"

    defects = p_data["defect_predictions"]
    assert len(defects) > 0
    assert defects[0]["entity_name"] == "PaymentGateway.charge"
    assert defects[0]["risk_level"] == "MEDIUM"

    regressions = p_data["regression_predictions"]
    assert len(regressions) > 0
    assert regressions[0]["regression_probability"] == 0.085

    hotspots = p_data["predictive_hotspots"]
    assert len(hotspots) > 0
    assert hotspots[0]["hotspot_id"] == "HOTSPOT-001"

    priorities = p_data["predictive_test_priorities"]
    assert len(priorities) > 0
    assert priorities[0]["action_priority"] == "MUST_RUN"

    models = p_data["model_health"]
    assert len(models) > 0
    assert models[0]["status"] == "ACTIVE_PRODUCTION"


def test_phase18_json_generator():
    defn = PhaseRegistry.get_by_number(18)
    provider = Phase18ReportProvider(defn)
    report_data = provider.build_report("proj-test-18")

    json_str = JsonReportGenerator.generate_json(report_data)
    parsed = json.loads(json_str)

    assert parsed["phase_number"] == 18
    assert parsed["phase_id"] == "PHASE_18"
    assert parsed["completion"]["overall"] == 100.0
    assert "predictive_summary" in parsed["phase_specific_data"]
    assert "defect_predictions" in parsed["phase_specific_data"]
    assert "predictive_hotspots" in parsed["phase_specific_data"]


def test_phase18_html_generator():
    defn = PhaseRegistry.get_by_number(18)
    provider = Phase18ReportProvider(defn)
    report_data = provider.build_report("proj-test-18")

    html_str = HtmlReportGenerator.generate_html(report_data)

    assert "<!DOCTYPE html>" in html_str
    assert "IBM BOB" in html_str and "Phase 18" in html_str
    assert "Predictive Quality Intelligence Summary" in html_str
    assert "Predictive Risk Hotspots" in html_str
    assert "Defect Density &amp; Component Risk Predictions" in html_str or "Defect Density & Component Risk Predictions" in html_str
    assert "Predictive Test Prioritization Suite" in html_str
    assert "Model Governance &amp; Calibration Audit" in html_str or "Model Governance & Calibration Audit" in html_str


def test_phase18_pdf_generator():
    defn = PhaseRegistry.get_by_number(18)
    provider = Phase18ReportProvider(defn)
    report_data = provider.build_report("proj-test-18")

    pdf_bytes = PdfReportGenerator.generate_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")


def test_phase18_csv_generator():
    defn = PhaseRegistry.get_by_number(18)
    provider = Phase18ReportProvider(defn)
    report_data = provider.build_report("proj-test-18")

    csv_str = CsvReportGenerator.generate_combined_csv(report_data)

    assert "IBM BOB Phase 18 Summary Report" in csv_str
    assert "SECTION: PREDICTIVE QUALITY SUMMARY" in csv_str
    assert "SECTION: PREDICTIVE HOTSPOTS" in csv_str
    assert "SECTION: DEFECT PREDICTIONS" in csv_str
    assert "SECTION: PREDICTIVE TEST PRIORITIZATION" in csv_str
    assert "SECTION: MODEL GOVERNANCE" in csv_str
    assert "SECTION: CAPABILITIES" in csv_str
