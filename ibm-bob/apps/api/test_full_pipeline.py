import asyncio

from app.config.database import AsyncSessionLocal, Base, engine
from app.models.project import Project
from app.models.repository import Repository
from app.services.scan_service import ScanService


async def test_pipeline():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        proj = Project(name="Pipeline Test Project")
        session.add(proj)
        await session.flush()

        repo = Repository(project_id=proj.id, name="ibm-bob-core", local_path=".")
        session.add(repo)
        await session.commit()

        scan_service = ScanService(session)
        scan = await scan_service.create_scan(repo.id)
        scan_id = scan.id
        print(f"[+] Scan Created: {scan_id}")

        await scan_service.run_scan(scan_id)

    async with AsyncSessionLocal() as session:
        scan_service = ScanService(session)
        res_scan = await scan_service.get_scan(scan_id)
        print(f"\n[+] Scan Final Status: {res_scan.status}")
        print(f"[+] Final Pipeline Stage: {res_scan.current_stage}")
        print(f"[+] Final Progress: {res_scan.progress}%")
        if res_scan.error_message:
            print(f"[!] Error Message: {res_scan.error_message}")
        assert res_scan.status == "completed"
        print("\n[OK] FULL 7-PHASE SCAN PIPELINE COMPLETED SUCCESSFULLY WITH 100% SUCCESS!")


if __name__ == "__main__":
    asyncio.run(test_pipeline())
