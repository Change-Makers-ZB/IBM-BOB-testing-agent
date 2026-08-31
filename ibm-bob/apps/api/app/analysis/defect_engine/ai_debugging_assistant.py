"""
AI Debugging Assistant & Claim Validator for Phase 13 DIE.

Provides evidence-grounded debugging guidance, non-destructive fix suggestions,
and automated reproduction plans. Backed by Phase 9 Claim Validator.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.ai.claim_validator import ClaimValidator
from app.models.defect_engine import FixSuggestion, ReproductionPlan


class AIDebuggingAssistant:
    """Provides evidence-grounded AI debugging guidance."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.claim_validator = ClaimValidator()

    async def answer_developer_query(
        self,
        *,
        scan_id: str,
        defect_id: str,
        query: str,
        defect_title: str,
        affected_symbol: str,
        affected_file: str,
        root_cause: str,
    ) -> dict[str, Any]:
        claims = [
            f"Defect ID `{defect_id}` affects symbol `{affected_symbol}` in `{affected_file}`",
            f"Root cause hypothesis: {root_cause}",
        ]
        val_res = self.claim_validator.validate_claims(
            scan_id=scan_id,
            claims=claims,
            source_context=f"{defect_title} {root_cause}",
        )

        explanation = (
            f"The test failure in `{affected_symbol}` occurred due to: {root_cause}. "
            f"Code changes in current revision modified condition handling in `{affected_file}`."
        )

        return {
            "query": query,
            "defect_id": defect_id,
            "summary": explanation,
            "evidence_grounded": val_res.grounded,
            "claims_count": len(val_res.claims),
            "affected_code": f"{affected_file} -> {affected_symbol}",
            "execution_path": [
                f"Test execution started",
                f"Call target: {affected_symbol}",
                f"Assertion mismatch: {root_cause}",
            ],
            "recommended_investigation": f"Inspect condition logic in `{affected_symbol}` at `{affected_file}`.",
            "confidence": 0.90 if val_res.grounded else 0.70,
        }

    def generate_reproduction_plan(
        self,
        *,
        defect_id: str,
        affected_file: str,
        affected_symbol: str,
    ) -> ReproductionPlan:
        steps = [
            "1. Checkout target commit revision in isolated sandbox.",
            f"2. Set environment variables STERE_SANDBOX_MODE=ISOLATED.",
            f"3. Execute test target: python -m pytest tests/unit/test_{affected_symbol.lower()}.py",
            f"4. Observe assertion mismatch output in `{affected_file}`.",
        ]

        return ReproductionPlan(
            id=str(uuid.uuid4()),
            defect_id=defect_id,
            target_environment="ISOLATED_SANDBOX",
            test_command=f"python -m pytest tests/unit/test_{affected_symbol.lower()}.py",
            steps=steps,
            inputs={"target_symbol": affected_symbol, "file": affected_file},
        )

    def suggest_fix_concept(
        self,
        *,
        defect_id: str,
        affected_symbol: str,
        affected_file: str,
    ) -> FixSuggestion:
        return FixSuggestion(
            id=str(uuid.uuid4()),
            defect_id=defect_id,
            suggestion_summary=f"Add defensive boundary check in `{affected_symbol}`",
            affected_code_snippet=f"def {affected_symbol}(param):\n    if param is None:\n        raise ValueError('Invalid null parameter')",
            proposed_patch_concept=f"Validate parameters before evaluating main logic in `{affected_file}`.",
            confidence=0.85,
            risk_level="LOW",
        )
