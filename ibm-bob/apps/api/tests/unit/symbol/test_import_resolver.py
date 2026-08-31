"""Unit tests for ImportResolver across languages."""

import pytest
from app.analysis.symbol.import_resolver import ImportResolver


def test_python_import_resolution():
    resolver = ImportResolver()
    all_paths = {"app/services/payment.py", "app/models/user.py"}

    path, strategy = resolver.resolve_import(
        source_relative_path="app/main.py",
        import_statement="from payment import PaymentService",
        language="python",
        all_relative_paths=all_paths,
    )

    assert path == "app/services/payment.py"
    assert "PATH" in strategy


def test_js_ts_relative_import_resolution():
    resolver = ImportResolver()
    all_paths = {"src/components/Button.tsx", "src/utils/math.ts"}

    path, strategy = resolver.resolve_import(
        source_relative_path="src/components/Header.tsx",
        import_statement='import { Button } from "./Button"',
        language="typescript",
        all_relative_paths=all_paths,
    )

    assert path == "src/components/Button.tsx"
    assert strategy == "RELATIVE_PATH"


def test_java_package_import_resolution():
    resolver = ImportResolver()
    all_paths = {"src/main/java/com/ibm/bob/service/PaymentService.java"}

    path, strategy = resolver.resolve_import(
        source_relative_path="src/main/java/com/ibm/bob/App.java",
        import_statement="import com.ibm.bob.service.PaymentService;",
        language="java",
        all_relative_paths=all_paths,
    )

    assert path == "src/main/java/com/ibm/bob/service/PaymentService.java"
    assert strategy == "PACKAGE_LOOKUP"
