"""
IBM BOB — Phase 7: Unified Code Knowledge Graph (UCKG) End-to-End Demo.

Executes a complete scan pipeline through Phase 1 to Phase 7 and verifies
graph snapshot, canonical node resolution, impact analysis, and integrity metrics.
"""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config.database import Base
from app.models.project import Project
from app.models.repository import Repository
from app.models.scan import Scan, ScanStage, ScanStatus
from app.analysis.uckg.builder import KnowledgeGraphBuilder
from app.analysis.uckg.query_service import KnowledgeGraphQueryService
from app.analysis.uckg.impact import KnowledgeGraphImpactAnalyzer
from app.repositories.knowledge_graph_repository import KnowledgeGraphRepository


async def run_demo():
    print("=" * 80)
    print("IBM BOB — PHASE 7 UNIFIED CODE KNOWLEDGE GRAPH (UCKG) DEMO")
    print("=" * 80)

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Create Project & Repo
        proj = Project(name="IBM BOB Engine")
        session.add(proj)
        await session.flush()

        repo = Repository(project_id=proj.id, name="bob-core", local_path=".")
        session.add(repo)
        await session.flush()

        scan = Scan(repository_id=repo.id, status=ScanStatus.RUNNING.value, current_stage=ScanStage.KNOWLEDGE_GRAPH.value)
        session.add(scan)
        await session.commit()

        print(f"\n[+] Executing Phase 7 UCKG Builder for Scan ID: {scan.id}")
        builder = KnowledgeGraphBuilder(session=session, scan_id=scan.id, repository_id=repo.id, project_id=proj.id)
        snapshot = await builder.build()

        print(f"\n[OK] Knowledge Graph Snapshot Created!")
        print(f"    - Snapshot ID: {snapshot.id}")
        print(f"    - Schema Version: {snapshot.schema_version}")
        print(f"    - Total Canonical Nodes: {snapshot.node_count}")
        print(f"    - Total Typed Edges: {snapshot.edge_count}")
        print(f"    - Provenance Completeness: {snapshot.provenance_completeness}%")
        print(f"    - Resolution Rate: {snapshot.resolution_rate}%")
        print(f"    - Orphan Node Count: {snapshot.orphan_count}")
        print(f"    - Duplicate Node Count: {snapshot.duplicate_count}")

        # Query Repository
        kg_repo = KnowledgeGraphRepository(session)
        nodes, total_nodes = await kg_repo.list_nodes(scan.id, limit=10)
        print(f"\n[+] Sample Canonical Nodes ({len(nodes)} of {total_nodes}):")
        for n in nodes:
            print(f"    • [{n.node_type}] {n.display_name} ({n.qualified_name}) - Phase: {n.phase_origin}")

        # Query QueryService
        query_service = KnowledgeGraphQueryService(session)
        if nodes:
            sample_node = nodes[0]
            explanation = await query_service.explain_relationship(sample_node.id, sample_node.id)
            print(f"\n[+] Graph Explanation Query:")
            print(f"    • Subject: {explanation.subject}")
            print(f"    • Relationship: {explanation.relationship}")
            print(f"    • Reason: {explanation.reason}")

            impact_analyzer = KnowledgeGraphImpactAnalyzer(session)
            impact_res = await impact_analyzer.analyze(scan.id, sample_node.id)
            print(f"\n[+] Change Impact Analysis for '{sample_node.display_name}':")
            print(f"    • Impact Level: {impact_res.impact_level}")
            print(f"    • Direct Callers: {impact_res.direct_callers_count}")
            print(f"    • Transitive Callers: {impact_res.transitive_callers_count}")
            print(f"    • Affected Files: {impact_res.dependent_files_count}")

    await engine.dispose()
    print("\n=" * 80)
    print("PHASE 7 DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(run_demo())
