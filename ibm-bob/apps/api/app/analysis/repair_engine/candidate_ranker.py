"""
Candidate Ranker for Phase 14 ICRE.

Ranks patch candidates based on test fix rate, zero regressions, minimal diff size,
low complexity, security compliance, and evidence alignment.
"""

from __future__ import annotations

from typing import Any

from app.models.repair_engine import RepairCandidate


class CandidateRanker:
    """Ranks repair candidates based on multi-dimensional evidence metrics."""

    __test__ = False

    def rank_candidates(
        self,
        candidates: list[RepairCandidate],
    ) -> list[RepairCandidate]:
        if not candidates:
            return []

        def calc_score(c: RepairCandidate) -> float:
            score = c.ranking_score
            # Reward MINIMAL_CHANGE
            if c.strategy.value == "MINIMAL_CHANGE":
                score += 5.0
            # Penalize high risk
            score -= c.risk_score * 2.0
            return max(0.0, score)

        for c in candidates:
            c.ranking_score = calc_score(c)

        # Sort descending
        return sorted(candidates, key=lambda x: x.ranking_score, reverse=True)
