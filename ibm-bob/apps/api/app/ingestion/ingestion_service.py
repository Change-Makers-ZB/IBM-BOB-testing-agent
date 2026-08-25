"""
Repository Ingestion Service.

Orchestrates the full Phase 1 ingestion pipeline:
  1. Validate repository source
  2. Walk directory tree (safely, with depth limits)
  3. Apply exclusion rules
  4. Detect languages
  5. Classify files
  6. Collect metrics (size, lines, sha256)
  7. Build and return the repository manifest

Security: Repository code is NEVER executed. All analysis is structural.
"""

from __future__ import annotations

import uuid
from collections import defaultdict
from pathlib import Path

import structlog

from app.analysis.classification.file_classifier import FileClassification, FileClassifier
from app.analysis.exclusion.exclusion_engine import ExclusionEngine
from app.analysis.language.language_detector import LanguageDetector
from app.analysis.manifest.manifest_models import (
    FileManifestRecord,
    LanguageStats,
    RepositoryManifest,
)
from app.common.exceptions import FileTooLargeError, IngestionError, RepositoryTooLargeError
from app.common.hashing import compute_sha256
from app.common.line_counter import count_lines, is_binary_file
from app.common.security import is_safe_path, is_symlink_safe
from app.config.settings import get_settings
from app.ingestion.repository_source import RepositorySource

log = structlog.get_logger(__name__)


class RepositoryIngestionService:
    """Orchestrates repository ingestion for a single scan.

    Designed to be instantiated per-scan with dependency-injected components.
    All defaults come from Settings; nothing is hardcoded.
    """

    def __init__(
        self,
        repository_id: uuid.UUID,
        scan_id: uuid.UUID,
        source: RepositorySource,
        exclusion_engine: ExclusionEngine | None = None,
        language_detector: LanguageDetector | None = None,
        classifier: FileClassifier | None = None,
        settings=None,
    ) -> None:
        self._repository_id = repository_id
        self._scan_id = scan_id
        self._source = source
        self._exclusion_engine = exclusion_engine or ExclusionEngine()
        self._language_detector = language_detector or LanguageDetector()
        self._classifier = classifier or FileClassifier()
        self._settings = settings or get_settings()

    def ingest(self) -> RepositoryManifest:
        """Run the ingestion pipeline and return the repository manifest.

        Raises:
            InvalidRepositoryError: If the source is invalid.
            RepositoryTooLargeError: If size/file limits are exceeded.
            IngestionError: On unexpected ingestion failure.
        """
        try:
            self._source.validate()
            root = self._source.get_root_path()

            log.info(
                "repository_ingestion_started",
                scan_id=str(self._scan_id),
                repository_id=str(self._repository_id),
                root=str(root),
            )

            manifest = RepositoryManifest(
                repository_id=self._repository_id,
                scan_id=self._scan_id,
            )

            # Collect top-level directories
            manifest.root_directories = [
                entry.name
                for entry in sorted(root.iterdir())
                if entry.is_dir()
                and not self._exclusion_engine.should_exclude(entry, root)
            ]

            # Walk the tree
            self._walk(root, root, manifest, depth=0)

            # Compute language percentages
            manifest.compute_language_percentages()

            log.info(
                "repository_ingestion_completed",
                scan_id=str(self._scan_id),
                total_files=manifest.total_files,
                ignored_files=manifest.ignored_files,
                source_files=manifest.source_files,
                test_files=manifest.test_files,
                total_bytes=manifest.total_bytes,
                total_lines=manifest.total_lines,
                languages=[lang.language for lang in manifest.languages],
            )

            return manifest

        except (RepositoryTooLargeError, FileTooLargeError):
            raise
        except Exception as exc:
            log.error(
                "repository_ingestion_failed",
                scan_id=str(self._scan_id),
                error=str(exc),
                exc_info=True,
            )
            raise IngestionError(f"Ingestion failed: {exc}") from exc

    def _walk(
        self,
        directory: Path,
        root: Path,
        manifest: RepositoryManifest,
        depth: int,
    ) -> None:
        """Recursively walk a directory tree, processing each file."""
        if depth > self._settings.MAX_DIRECTORY_DEPTH:
            log.warning(
                "max_depth_exceeded",
                path=str(directory),
                max_depth=self._settings.MAX_DIRECTORY_DEPTH,
            )
            return

        try:
            entries = sorted(directory.iterdir())
        except PermissionError:
            log.warning("permission_denied", path=str(directory))
            return

        for entry in entries:
            # Safety: reject symlinks pointing outside repo root
            if entry.is_symlink() and not is_symlink_safe(entry, root):
                log.warning("unsafe_symlink_skipped", path=str(entry))
                manifest.ignored_files += 1
                continue

            # Safety: reject paths that escape root
            if not is_safe_path(root, entry):
                log.warning("unsafe_path_skipped", path=str(entry))
                manifest.ignored_files += 1
                continue

            # Exclusion check
            if self._exclusion_engine.should_exclude(entry, root):
                log.debug("file_excluded", path=str(entry.relative_to(root)))
                manifest.ignored_files += 1
                continue

            if entry.is_dir():
                self._walk(entry, root, manifest, depth=depth + 1)
            elif entry.is_file():
                self._process_file(entry, root, manifest)

    def _process_file(
        self,
        path: Path,
        root: Path,
        manifest: RepositoryManifest,
    ) -> None:
        """Process a single file and append its record to the manifest."""
        # File count limit
        if manifest.total_files >= self._settings.MAX_FILES:
            raise RepositoryTooLargeError(
                f"Repository exceeds maximum file count: {self._settings.MAX_FILES}"
            )

        # File size limit
        try:
            size_bytes = path.stat().st_size
        except OSError:
            log.warning("file_stat_failed", path=str(path))
            return

        if size_bytes > self._settings.MAX_FILE_SIZE_BYTES:
            log.warning(
                "file_too_large_skipped",
                path=str(path.relative_to(root)),
                size_bytes=size_bytes,
                limit=self._settings.MAX_FILE_SIZE_BYTES,
            )
            manifest.ignored_files += 1
            return

        # Total size limit
        if manifest.total_bytes + size_bytes > self._settings.MAX_TOTAL_REPOSITORY_SIZE_BYTES:
            raise RepositoryTooLargeError(
                f"Repository exceeds maximum total size: "
                f"{self._settings.MAX_TOTAL_REPOSITORY_SIZE_BYTES} bytes"
            )

        relative_path = str(path.relative_to(root))
        filename = path.name
        extension = path.suffix

        # Binary detection
        binary = is_binary_file(path)

        # Language detection (structural only — no content read)
        lang_def = self._language_detector.detect(path)
        language = lang_def.name if lang_def else None
        parser_supported = lang_def.parser_supported if lang_def else False

        # File classification
        classification = self._classifier.classify(relative_path, filename, extension)
        is_test = self._classifier.is_test_file(relative_path, filename)
        is_generated = classification == FileClassification.GENERATED

        # Line counting (binary files get 0 lines)
        line_count = 0 if binary else count_lines(path)

        # SHA-256 hash
        sha256 = None
        try:
            sha256 = compute_sha256(path)
        except OSError:
            log.warning("hash_failed", path=str(path))

        record = FileManifestRecord(
            path=str(path),
            relative_path=relative_path,
            filename=filename,
            extension=extension or None,
            language=language,
            classification=classification.value,
            size_bytes=size_bytes,
            line_count=line_count,
            sha256=sha256,
            is_binary=binary,
            is_generated=is_generated,
            is_test=is_test,
            parser_supported=parser_supported,
        )

        manifest.file_records.append(record)
        manifest.total_files += 1
        manifest.total_bytes += size_bytes
        manifest.total_lines += line_count

        if binary:
            manifest.binary_files += 1

        # Update classification counts
        cls_map = {
            FileClassification.SOURCE: "source_files",
            FileClassification.TEST: "test_files",
            FileClassification.CONFIGURATION: "configuration_files",
            FileClassification.DOCUMENTATION: "documentation_files",
            FileClassification.ASSET: "asset_files",
            FileClassification.GENERATED: "generated_files",
            FileClassification.DEPENDENCY: "dependency_files",
            FileClassification.UNKNOWN: "unknown_files",
        }
        attr = cls_map.get(classification, "unknown_files")
        setattr(manifest, attr, getattr(manifest, attr) + 1)

        # Update language stats
        if language:
            existing = next(
                (ls for ls in manifest.languages if ls.language == language), None
            )
            if existing:
                existing.file_count += 1
                existing.line_count += line_count
                existing.byte_count += size_bytes
            else:
                manifest.languages.append(
                    LanguageStats(
                        language=language,
                        file_count=1,
                        line_count=line_count,
                        byte_count=size_bytes,
                    )
                )

        log.debug(
            "file_discovered",
            path=relative_path,
            language=language,
            classification=classification.value,
            size_bytes=size_bytes,
        )
