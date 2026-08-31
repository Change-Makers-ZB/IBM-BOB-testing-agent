"""
Unit tests for SecretRedactor module.
"""

from app.analysis.ai.providers.secret_redactor import SecretRedactor


def test_secret_redactor():
    redactor = SecretRedactor()

    raw_text = 'api_key = "AKIA1234567890ABCDEF" and password = "super_secret_pass"'
    redacted = redactor.redact(raw_text)

    assert "AKIA1234567890ABCDEF" not in redacted
    assert "[REDACTED_SECRET]" in redacted


def test_clean_text():
    redactor = SecretRedactor()
    text = "def checkout(cart): return cart.total()"
    assert redactor.redact(text) == text
