"""
Unit tests for ClaimValidator & Hallucination Guard.
"""

from app.analysis.ai.claim_validator import ClaimValidator
from app.analysis.ai.evidence_bundle import EvidenceBundle


def test_claim_validator_grounding():
    validator = ClaimValidator()
    bundle = EvidenceBundle(
        bundle_id="b1",
        scan_id="s1",
        query="processPayment",
        symbols=[{"id": "sym1", "name": "processPayment", "file_path": "app/services/payment.py"}],
        source_snippets=[{"file_path": "app/services/payment.py", "start_line": 1}],
        logic_findings=[{"rule_id": "LIE-001", "title": "Unreachable Code"}],
    )

    raw_claims = [
        {"statement": "Symbol processPayment is defined in file app/services/payment.py", "claim_type": "FACT", "certainty": "PROVEN"},
        {"statement": "Finding LIE-001 was detected", "claim_type": "FACT", "certainty": "PROVEN"},
        {"statement": "NonexistentFunction handles credit cards", "claim_type": "FACT", "certainty": "PROVEN"},
    ]

    validated_claims, valid_cnt, rejected_cnt = validator.validate_claims(raw_claims, "Summary text", bundle)

    assert len(validated_claims) == 3
    # The first two claims reference processPayment and LIE-001 which exist
    # The third claim references NonexistentFunction which should be downgraded or rejected
    assert valid_cnt >= 2
