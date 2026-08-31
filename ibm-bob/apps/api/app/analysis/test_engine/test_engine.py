"""
Master Test Engine Orchestrator for Phase 11 ITE.

Coordinates Test Design -> Test Data -> Oracles -> Code Generation ->
Validation & Security -> Smell Analysis -> Persistence.
"""

from __future__ import annotations

import time
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.test_engine.negative_test_engine import NegativeTestEngine
from app.analysis.test_engine.oracle_engine import OracleEngine
from app.analysis.test_engine.test_code_generator import TestCodeGenerator
from app.analysis.test_engine.test_code_validator import TestCodeValidator
from app.analysis.test_engine.test_data_engine import TestDataEngine
from app.analysis.test_engine.test_design_engine import TestDesignEngine
from app.analysis.test_engine.test_smell_analyzer import TestSmellAnalyzer
from app.analysis.test_engine.test_staleness_detector import TestStalenessDetector
from app.models.test_engine import TestArtifact, TestCodeArtifact, TestDesign, TestGenerationStatus
from app.repositories.test_engine_repository import TestEngineRepository

log = structlog.get_logger(__name__)


class MasterTestEngine:
    """Master pipeline orchestrator for Phase 11 Intelligent Test Engine."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.design_engine = TestDesignEngine(session)
        self.data_engine = TestDataEngine(session)
        self.oracle_engine = OracleEngine(session)
        self.negative_engine = NegativeTestEngine(session)
        self.code_generator = TestCodeGenerator()
        self.validator = TestCodeValidator()
        self.smell_analyzer = TestSmellAnalyzer()
        self.staleness_detector = TestStalenessDetector()
        self.repository = TestEngineRepository(session)

    async def generate_test_pipeline(
        self,
        *,
        scan_id: str,
        target_name: str,
        test_type: str = "UNIT_TEST",
        framework: str = "pytest",
        language: str = "python",
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        log.info("test_generation_pipeline_started", scan_id=scan_id, target_name=target_name)

        # 1. Test Design
        design = await self.design_engine.design_test(
            scan_id=scan_id,
            target_name=target_name,
            test_type=test_type,
        )

        # 2. Test Data Generation
        data_records = await self.data_engine.generate_test_data(
            scan_id=scan_id,
            target_name=target_name,
        )

        # 3. Test Oracles Derivation
        oracles = await self.oracle_engine.generate_oracles(
            scan_id=scan_id,
            target_name=target_name,
            test_type=test_type,
        )

        # 4. Code Generation
        artifact, code_artifact = self.code_generator.generate_code_artifact(
            scan_id=scan_id,
            target_name=target_name,
            design=design,
            framework=framework,
            language=language,
        )

        # Compute evidence fingerprint
        artifact.evidence_fingerprint = self.staleness_detector.compute_fingerprint(
            target_name, artifact.content
        )

        # 5. Static & Security Validation
        val_res = self.validator.validate_code(code_artifact.code_content, language=language)
        code_artifact.syntax_valid = val_res.syntax_valid
        code_artifact.symbols_resolved = val_res.symbols_resolved
        code_artifact.framework_valid = val_res.framework_valid
        code_artifact.security_clean = val_res.security_clean
        code_artifact.validation_issues = val_res.issues

        if not val_res.syntax_valid or not val_res.security_clean:
            artifact.status = TestGenerationStatus.FAILED_VALIDATION

        # 6. Test Smell Analysis
        smells = self.smell_analyzer.analyze_smells(scan_id, artifact.id, code_artifact.code_content)

        # 7. Persistence
        await self.repository.save_test_generation(
            scan_id=scan_id,
            artifact=artifact,
            design=design,
            data_records=data_records,
            oracles=oracles,
            code_artifact=code_artifact,
            smells=smells,
        )

        dt_ms = (time.perf_counter() - t0) * 1000.0
        log.info("test_generation_pipeline_completed", scan_id=scan_id, latency_ms=dt_ms)

        return {
            "artifact_id": artifact.id,
            "scan_id": scan_id,
            "target_symbol": target_name,
            "test_type": artifact.type.value,
            "file_path": artifact.file_path,
            "status": artifact.status.value,
            "confidence": artifact.confidence,
            "risk": artifact.risk,
            "data_records_count": len(data_records),
            "oracles_count": len(oracles),
            "smells_count": len(smells),
            "syntax_valid": code_artifact.syntax_valid,
            "security_clean": code_artifact.security_clean,
            "latency_ms": dt_ms,
        }
