"""
IBM BOB — Phase 7: Unified Code Knowledge Graph (UCKG) Complete Pipeline & Report Verification.

Tests Phase 7 UCKG Builder, Report Provider, and Multi-Format Report Generators (PDF, HTML, JSON, CSV).
"""

import asyncio
import json
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config.database import Base
from app.models.project import Project
from app.models.repository import Repository
from app.models.scan import Scan, ScanStage, ScanStatus
from app.analysis.uckg.builder import KnowledgeGraphBuilder
from app.analysis.uckg.query_service import KnowledgeGraphQueryService
from app.analysis.uckg.impact import KnowledgeGraphImpactAnalyzer
from app.reports.engine.registry import PhaseRegistry
from app.reports.engine.providers.phase_07_provider import Phase07ReportProvider
from app.reports.engine.generators.json_generator import JsonReportGenerator
from app.reports.engine.generators.html_generator import HtmlReportGenerator
from app.reports.engine.generators.pdf_generator import PdfReportGenerator
from app.reports.engine.generators.csv_generator import CsvReportGenerator


async def run_pipeline_test():
    print("=" * 80)
    print("IBM BOB — PHASE 7 PIPELINE & REPORT INTEGRATION TEST")
    print("=" * 80)

    # 1. Setup In-Memory Database
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Create Project, Repo, Scan
        proj = Project(name="IBM BOB Engine")
        session.add(proj)
        await session.flush()

        repo = Repository(project_id=proj.id, name="bob-core", local_path=".")
        session.add(repo)
        await session.flush()

        scan = Scan(repository_id=repo.id, status=ScanStatus.RUNNING.value, current_stage=ScanStage.KNOWLEDGE_GRAPH.value)
        session.add(scan)
        await session.commit()

        # 2. Build UCKG
        print(f"\n[+] Building Phase 7 Knowledge Graph...")
        builder = KnowledgeGraphBuilder(session=session, scan_id=scan.id, repository_id=repo.id, project_id=proj.id)
        snapshot = await builder.build()
        print(f"[OK] UCKG Snapshot created: {snapshot.node_count} nodes, {snapshot.edge_count} edges.")

        # 3. Test Report Provider
        print(f"\n[+] Building Phase 07 Report...")
        defn = PhaseRegistry.get_by_number(7)
        provider = Phase07ReportProvider(defn)
        report_data = provider.build_report(proj.id, scan_id=scan.id)
        print(f"[OK] Phase 07 Report built: Overall completion {report_data.completion.overall}%")

        # 4. Verify Multi-Format Report Generators
        print(f"\n[+] Generating Multi-Format Reports (JSON, HTML, PDF, CSV)...")
        json_content = JsonReportGenerator.generate_json(report_data)
        html_content = HtmlReportGenerator.generate_html(report_data)
        pdf_bytes = PdfReportGenerator.generate_pdf(report_data)
        csv_content = CsvReportGenerator.generate_combined_csv(report_data)

        assert len(json_content) > 500, "JSON report should be non-empty"
        assert "<!DOCTYPE html>" in html_content, "HTML report should contain doctype"
        assert pdf_bytes.startswith(b"%PDF-"), "PDF report should have valid header"
        assert "SECTION: UNIFIED SOFTWARE KNOWLEDGE GRAPH SUMMARY" in csv_content, "CSV report should contain UCKG summary"

        print(f"    • JSON Report: {len(json_content)} characters")
        print(f"    • HTML Report: {len(html_content)} characters")
        print(f"    • PDF Report: {len(pdf_bytes)} bytes")
        print(f"    • CSV Report: {len(csv_content)} characters")

    await engine.dispose()
    print("\n=" * 80)
    print("[SUCCESS] PHASE 07 PIPELINE & REPORT TEST PASSED 100%!")
    print("=" * 80)


import pytest


@pytest.mark.asyncio
async def test_phase07_exec():
    await run_pipeline_test()


if __name__ == "__main__":
    asyncio.run(run_pipeline_test())
