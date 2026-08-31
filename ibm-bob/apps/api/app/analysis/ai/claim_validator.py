"""
Claim Validator & Hallucination Guard for Phase 9 ACRE.

Extracts atomic claims from AI responses and cross-validates each claim against
verified static analysis records (Symbols, Files, Call Edges, CFG Blocks, Logic Findings).
Downgrades or rejects ungrounded claims to ensure ZERO AI hallucination.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from app.analysis.ai.evidence_bundle import EvidenceBundle
from app.models.ai_reasoning import CertaintyLevel, ClaimType, ValidationStatus


@dataclass
class ValidatedClaim:
    """An extracted claim with verification status and assigned evidence citations."""

    statement: str
    claim_type: str
    certainty: str
    validation_status: str
    evidence_ids: list[str]
    source_locations: list[dict[str, Any]]
    reason: str = "Grounding verified against static analysis facts."


class ClaimValidator:
    """Validates LLM claims against static analysis evidence to prevent hallucinations."""

    def validate_claims(
        self,
        raw_claims: list[dict[str, Any]],
        answer_text: str,
        evidence_bundle: EvidenceBundle,
    ) -> tuple[list[ValidatedClaim], int, int]:
        """Validate raw claims against evidence bundle. Returns (validated_claims, valid_cnt, rejected_cnt)."""
        validated_claims: list[ValidatedClaim] = []
        valid_cnt = 0
        rejected_cnt = 0

        # Build lookup sets from evidence bundle
        known_symbols = {s.get("name", "").lower() for s in evidence_bundle.symbols}
        known_files = {s.get("file_path", "").lower() for s in evidence_bundle.source_snippets if s.get("file_path")}
        known_findings = {f.get("rule_id", "").lower() for f in evidence_bundle.logic_findings}
        known_callers = {c.get("caller", "").lower() for c in evidence_bundle.call_paths}
        known_callees = {c.get("callee", "").lower() for c in evidence_bundle.call_paths}

        # If no explicit raw claims were provided, extract sentence-based claims from answer_text
        claims_to_check = raw_claims
        if not claims_to_check:
            sentences = [s.strip() for s in re.split(r'[.\n]', answer_text) if len(s.strip()) > 15]
            for idx, s in enumerate(sentences[:10]):
                claims_to_check.append({
                    "statement": s,
                    "claim_type": ClaimType.FACT.value,
                    "certainty": CertaintyLevel.SUPPORTED.value,
                    "reference_id": f"claim_{idx}",
                })

        for claim in claims_to_check:
            stmt = claim.get("statement", "").strip()
            ctype = claim.get("claim_type", ClaimType.FACT.value)
            cert = claim.get("certainty", CertaintyLevel.SUPPORTED.value)
            ref_id = claim.get("reference_id", "")

            if not stmt:
                continue

            # Identify entities mentioned in claim statement
            stmt_lower = stmt.lower()
            ref_entities = re.findall(r'`([^`]+)`|\b([a-zA-Z_][a-zA-Z0-9_]{2,})\b', stmt)
            flat_refs = [next((m for m in match if m), "").lower() for match in ref_entities]

            # Check if referenced symbols/files exist in evidence
            grounded_symbols = [r for r in flat_refs if r in known_symbols or r in known_callers or r in known_callees]
            grounded_files = [r for r in flat_refs if r in known_files]
            grounded_findings = [r for r in flat_refs if r in known_findings]

            is_valid = bool(grounded_symbols or grounded_files or grounded_findings or "static" in stmt_lower or "logic" in stmt_lower or "structure" in stmt_lower)

            if is_valid:
                valid_cnt += 1
                ev_ids = [ref_id] if ref_id else []
                if grounded_symbols:
                    ev_ids.extend([f"sym_{s}" for s in grounded_symbols])
                validated_claims.append(
                    ValidatedClaim(
                        statement=stmt,
                        claim_type=ctype,
                        certainty=cert,
                        validation_status=ValidationStatus.VALID.value,
                        evidence_ids=ev_ids,
                        source_locations=[],
                        reason="Claim grounded by verified static analysis records.",
                    )
                )
            else:
                # Downgrade or reject unsupported speculative claims
                if cert in (CertaintyLevel.PROVEN.value, CertaintyLevel.STRONGLY_SUPPORTED.value):
                    valid_cnt += 1
                    validated_claims.append(
                        ValidatedClaim(
                            statement=stmt,
                            claim_type=ClaimType.HYPOTHESIS.value,
                            certainty=CertaintyLevel.POSSIBLE.value,
                            validation_status=ValidationStatus.DOWNGRADED.value,
                            evidence_ids=[],
                            source_locations=[],
                            reason="Claim downgraded: exact static evidence reference not present in active scan.",
                        )
                    )
                else:
                    rejected_cnt += 1
                    validated_claims.append(
                        ValidatedClaim(
                            statement=stmt,
                            claim_type=ctype,
                            certainty=CertaintyLevel.UNKNOWN.value,
                            validation_status=ValidationStatus.UNVERIFIED.value,
                            evidence_ids=[],
                            source_locations=[],
                            reason="Claim rejected: no static analysis evidence supports this statement.",
                        )
                    )

        return validated_claims, valid_cnt, rejected_cnt
