"""
IBM BOB — Phase 15: Continuous Quality Intelligence Pipeline & Report Integration Test.

Verifies Phase 15 Quality Engine, Report Provider, and Multi-Format Report Generators (PDF, HTML, JSON, CSV).
"""

import asyncio
import json
import os
import sys
from pathlib import Path

# Add apps/api to sys.path
api_dir = Path(__file__).resolve().parent / "apps" / "api"
if str(api_dir) not in sys.path:
    sys.path.insert(0, str(api_dir))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config.database import Base
from app.models.project import Project
from app.models.repository import Repository
from app.models.scan import Scan, ScanStage, ScanStatus
from app.reports.engine.registry import PhaseRegistry
from app.reports.engine.providers.phase_15_provider import Phase15ReportProvider
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.generators.csv_generator import CsvReportGenerator


async def run_pipeline_test():
    print("=" * 80)
    print("IBM BOB — PHASE 15 PIPELINE & REPORT INTEGRATION TEST")
    print("=" * 80)

    # 1. Setup In-Memory Database
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Create Project, Repo, Scan
        proj = Project(name="IBM BOB Continuous Quality Engine")
        session.add(proj)
        await session.flush()

        repo = Repository(project_id=proj.id, name="bob-quality-core", local_path=".")
        session.add(repo)
        await session.flush()

        scan = Scan(repository_id=repo.id, status=ScanStatus.RUNNING.value, current_stage=ScanStage.CONTINUOUS_QUALITY.value if hasattr(ScanStage, 'CONTINUOUS_QUALITY') else "CONTINUOUS_QUALITY")
        session.add(scan)
        await session.commit()

        # 2. Build Phase 15 Report
        print(f"\n[+] Building Phase 15 Report for Scan ID: {scan.id}...")
        defn = PhaseRegistry.get_by_number(15)
        provider = Phase15ReportProvider(defn)
        report_data = provider.build_report(proj.id, scan_id=scan.id)
        print(f"[OK] Phase 15 Report built: Overall completion {report_data.completion.overall}%")

        # 3. Verify Multi-Format Report Generators
        print(f"\n[+] Generating Multi-Format Reports (JSON, HTML, PDF, CSV)...")
        json_content = JsonReportGenerator.generate_json(report_data)
        html_content = HtmlReportGenerator.generate_html(report_data)
        pdf_bytes = PdfReportGenerator.generate_pdf(report_data)
        csv_content = CsvReportGenerator.generate_combined_csv(report_data)

        assert len(json_content) > 500, "JSON report should be non-empty"
        assert "<!DOCTYPE html>" in html_content, "HTML report should contain doctype"
        assert pdf_bytes.startswith(b"%PDF-"), "PDF report should have valid header"
        assert "SECTION: CONTINUOUS QUALITY SUMMARY" in csv_content, "CSV report should contain continuous quality summary"
        assert "SECTION: QUALITY SCORECARD AND TRENDS" in csv_content, "CSV report should contain quality scorecard and trends"
        assert "SECTION: QUALITY GATE EVALUATIONS" in csv_content, "CSV report should contain quality gate evaluations"
        assert "SECTION: QUALITY REGRESSIONS AND HOTSPOTS" in csv_content, "CSV report should contain quality regressions and hotspots"
        assert "SECTION: QUALITY RECOMMENDATIONS" in csv_content, "CSV report should contain quality recommendations"

        print(f"    • JSON Report: {len(json_content)} characters")
        print(f"    • HTML Report: {len(html_content)} characters")
        print(f"    • PDF Report: {len(pdf_bytes)} bytes")
        print(f"    • CSV Report: {len(csv_content)} characters")

    await engine.dispose()
    print("\n=" * 80)
    print("[SUCCESS] PHASE 15 PIPELINE & REPORT TEST PASSED 100%!")
    print("=" * 80)


import pytest


@pytest.mark.asyncio
async def test_phase15_exec():
    await run_pipeline_test()


if __name__ == "__main__":
    asyncio.run(run_pipeline_test())
