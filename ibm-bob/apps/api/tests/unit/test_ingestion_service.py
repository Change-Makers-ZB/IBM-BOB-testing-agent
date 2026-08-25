"""
Unit tests for RepositoryIngestionService.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest

from app.ingestion.ingestion_service import RepositoryIngestionService
from app.ingestion.local_directory_source import LocalDirectorySource


class TestRepositoryIngestionService:
    def _make_service(self, path: Path) -> RepositoryIngestionService:
        return RepositoryIngestionService(
            repository_id=uuid.uuid4(),
            scan_id=uuid.uuid4(),
            source=LocalDirectorySource(str(path)),
        )

    def test_ingestion_produces_manifest(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        assert manifest.total_files > 0
        assert manifest.total_bytes > 0

    def test_source_files_are_detected(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        assert manifest.source_files > 0

    def test_test_files_are_detected(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        assert manifest.test_files > 0

    def test_node_modules_are_excluded(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        paths = [fr.relative_path for fr in manifest.file_records]
        assert not any("node_modules" in p for p in paths)

    def test_dist_excluded(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        paths = [fr.relative_path for fr in manifest.file_records]
        assert not any("dist" in p for p in paths)

    def test_pycache_excluded(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        paths = [fr.relative_path for fr in manifest.file_records]
        assert not any("__pycache__" in p for p in paths)

    def test_python_language_detected(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        lang_names = [ls.language for ls in manifest.languages]
        assert "Python" in lang_names

    def test_typescript_language_detected(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        lang_names = [ls.language for ls in manifest.languages]
        assert "TypeScript" in lang_names

    def test_manifest_has_language_percentages(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        for lang in manifest.languages:
            assert 0.0 <= lang.percentage <= 100.0

    def test_language_percentages_sum_to_100(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        total = sum(lang.percentage for lang in manifest.languages)
        assert abs(total - 100.0) < 0.1, f"Percentages sum to {total}, expected ~100"

    def test_file_records_have_sha256(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        text_files = [fr for fr in manifest.file_records if not fr.is_binary]
        assert all(fr.sha256 is not None for fr in text_files)

    def test_file_records_have_line_counts(self, sample_repo: Path):
        service = self._make_service(sample_repo)
        manifest = service.ingest()

        py_files = [fr for fr in manifest.file_records if fr.language == "Python"]
        assert all(fr.line_count > 0 for fr in py_files)

    def test_invalid_path_raises(self):
        from app.common.exceptions import InvalidRepositoryError
        service = RepositoryIngestionService(
            repository_id=uuid.uuid4(),
            scan_id=uuid.uuid4(),
            source=LocalDirectorySource("/nonexistent/path/that/does/not/exist"),
        )
        with pytest.raises((InvalidRepositoryError, Exception)):
            service.ingest()

    def test_empty_directory_produces_empty_manifest(self, tmp_path: Path):
        service = self._make_service(tmp_path)
        manifest = service.ingest()
        assert manifest.total_files == 0
        assert manifest.total_bytes == 0
