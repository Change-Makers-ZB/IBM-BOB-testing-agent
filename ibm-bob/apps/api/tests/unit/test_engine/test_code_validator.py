"""
Unit tests for TestCodeValidator security guardrails.
"""

from app.analysis.test_engine.test_code_validator import TestCodeValidator


def test_code_validator_clean_code():
    validator = TestCodeValidator()
    clean_code = "def test_foo():\n    assert 1 == 1\n"
    res = validator.validate_code(clean_code, language="python")

    assert res.syntax_valid is True
    assert res.security_clean is True
    assert len(res.issues) == 0


def test_code_validator_destructive_code():
    validator = TestCodeValidator()
    bad_code = "import os\ndef test_bad():\n    os.system('rm -rf /')\n"
    res = validator.validate_code(bad_code, language="python")

    assert res.security_clean is False
    assert any("Destructive command" in issue for issue in res.issues)
