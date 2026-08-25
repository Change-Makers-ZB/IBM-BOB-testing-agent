"""
Unit tests for FileClassifier.
"""

from __future__ import annotations

import pytest

from app.analysis.classification.file_classifier import FileClassification, FileClassifier


class TestFileClassifier:
    def setup_method(self):
        self.classifier = FileClassifier()

    # -------------------------------------------------------------------------
    # Source files
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("path,filename,ext", [
        ("src/main.py", "main.py", ".py"),
        ("lib/utils.ts", "utils.ts", ".ts"),
        ("src/App.tsx", "App.tsx", ".tsx"),
        ("backend/api.go", "api.go", ".go"),
        ("src/Main.java", "Main.java", ".java"),
    ])
    def test_classifies_source_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.SOURCE

    # -------------------------------------------------------------------------
    # Test files
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("path,filename,ext", [
        ("tests/test_main.py", "test_main.py", ".py"),
        ("tests/test_utils.py", "test_utils.py", ".py"),
        ("src/__tests__/App.test.tsx", "App.test.tsx", ".tsx"),
        ("src/components/Button.spec.ts", "Button.spec.ts", ".ts"),
        ("test/MainTest.java", "MainTest.java", ".java"),
        ("backend/api_test.go", "api_test.go", ".go"),
    ])
    def test_classifies_test_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.TEST

    def test_test_directory_classifies_all_files(self):
        result = self.classifier.classify("tests/helpers.py", "helpers.py", ".py")
        assert result == FileClassification.TEST

    # -------------------------------------------------------------------------
    # Configuration files
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("path,filename,ext", [
        ("pyproject.toml", "pyproject.toml", ".toml"),
        ("package.json", "package.json", ".json"),
        (".env.example", ".env.example", ""),
        ("docker-compose.yml", "docker-compose.yml", ".yml"),
        ("tsconfig.json", "tsconfig.json", ".json"),
    ])
    def test_classifies_configuration_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.CONFIGURATION

    # -------------------------------------------------------------------------
    # Documentation files
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("path,filename,ext", [
        ("README.md", "README.md", ".md"),
        ("docs/architecture.md", "architecture.md", ".md"),
        ("CHANGELOG.md", "CHANGELOG.md", ".md"),
    ])
    def test_classifies_documentation_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.DOCUMENTATION

    # -------------------------------------------------------------------------
    # Generated/dependency directories
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("path,filename,ext", [
        ("node_modules/react/index.js", "index.js", ".js"),
        (".venv/lib/python3.12/site.py", "site.py", ".py"),
        ("venv/lib/python3.11/os.py", "os.py", ".py"),
    ])
    def test_classifies_dependency_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.DEPENDENCY

    @pytest.mark.parametrize("path,filename,ext", [
        ("dist/bundle.js", "bundle.js", ".js"),
        ("build/output.js", "output.js", ".js"),
        (".next/server/page.js", "page.js", ".js"),
    ])
    def test_classifies_generated_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.GENERATED

    # -------------------------------------------------------------------------
    # Asset files
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("path,filename,ext", [
        ("assets/logo.png", "logo.png", ".png"),
        ("public/favicon.ico", "favicon.ico", ".ico"),
        ("fonts/Inter.ttf", "Inter.ttf", ".ttf"),
    ])
    def test_classifies_asset_files(self, path, filename, ext):
        result = self.classifier.classify(path, filename, ext)
        assert result == FileClassification.ASSET

    # -------------------------------------------------------------------------
    # is_test_file helper
    # -------------------------------------------------------------------------
    def test_is_test_file_returns_true_for_test_paths(self):
        assert self.classifier.is_test_file("tests/test_main.py", "test_main.py") is True
        assert self.classifier.is_test_file("src/App.spec.ts", "App.spec.ts") is True

    def test_is_test_file_returns_false_for_source(self):
        assert self.classifier.is_test_file("src/main.py", "main.py") is False
