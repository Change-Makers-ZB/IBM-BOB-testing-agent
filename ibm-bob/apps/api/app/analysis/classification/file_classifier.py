"""
File classification — assigns a FileClassification to each discovered file.

Classification types:
  SOURCE       — Primary source code files
  TEST         — Test files and test directories
  CONFIGURATION — Config files (yaml, json, toml, ini, env, etc.)
  DOCUMENTATION — Docs, READMEs, markdown
  ASSET        — Images, fonts, static media
  GENERATED    — Auto-generated code (migrations, build artifacts)
  DEPENDENCY   — Third-party dependency code
  UNKNOWN      — Cannot be classified
"""

from __future__ import annotations

import re
from enum import Enum
from pathlib import Path


class FileClassification(str, Enum):
    """Possible file classifications."""

    SOURCE = "source"
    TEST = "test"
    CONFIGURATION = "configuration"
    DOCUMENTATION = "documentation"
    ASSET = "asset"
    GENERATED = "generated"
    DEPENDENCY = "dependency"
    UNKNOWN = "unknown"


# ---------------------------------------------------------------------------
# Path-based classification rules
# ---------------------------------------------------------------------------

# Directory name patterns that indicate test files (highest priority)
_TEST_DIRECTORY_PATTERNS = re.compile(
    r"(^|[\\/])(tests?|__tests?__|spec|e2e|integration[\-_]tests?|unit[\-_]tests?)([\\/]|$)",
    re.IGNORECASE,
)

# Filename patterns that indicate test files
_TEST_FILENAME_PATTERNS = re.compile(
    r"\.(test|spec)\.(ts|tsx|js|jsx|py|java|cs|go|dart|cpp|rb)$"
    r"|_test\.(go|py|java|cs|dart)$"
    r"|Test\.(java|cs)$"
    r"|_spec\.(rb)$",
    re.IGNORECASE,
)

# Generated code patterns
_GENERATED_DIRECTORY_PATTERNS = re.compile(
    r"(^|[\\/])(dist|build|out|target|\.next|\.nuxt|\.output|generated|auto[\-_]generated)([\\/]|$)",
    re.IGNORECASE,
)
_GENERATED_FILENAME_PATTERNS = re.compile(
    r"(\.generated\.|\.auto\.|\.pb\.|_pb2\.py|_generated\.|migration.*\.py$)",
    re.IGNORECASE,
)

# Dependency directory patterns
_DEPENDENCY_DIRECTORY_PATTERNS = re.compile(
    r"(^|[\\/])(node_modules|vendor|\.venv|venv|env|__pycache__|site[\-_]packages|Pods|Carthage|\.gradle)([\\/]|$)",
    re.IGNORECASE,
)

# Documentation filename/extension patterns
_DOCUMENTATION_EXTENSIONS = frozenset({
    ".md", ".mdx", ".markdown", ".rst", ".txt", ".pdf", ".adoc", ".asciidoc",
})
_DOCUMENTATION_FILENAMES = frozenset({
    "readme", "changelog", "contributing", "license", "authors", "notice",
    "history", "todo", "roadmap",
})

# Asset extensions
_ASSET_EXTENSIONS = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".bmp", ".tiff",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".mp4", ".webm", ".mov", ".avi", ".mp3", ".wav", ".ogg",
    ".zip", ".tar", ".gz", ".7z", ".rar",
    ".pdf",
})

# Configuration file extensions and filenames
_CONFIGURATION_EXTENSIONS = frozenset({
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".config",
    ".env", ".properties", ".xml", ".plist",
})
_CONFIGURATION_FILENAMES = frozenset({
    ".env", ".env.example", ".env.local", ".env.production", ".env.development",
    ".editorconfig", ".gitignore", ".gitattributes", ".dockerignore",
    "dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "makefile", "rakefile", "gemfile", "procfile",
    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "pyproject.toml", "setup.cfg", "setup.py", "requirements.txt",
    "go.mod", "go.sum", "cargo.toml", "cargo.lock",
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "pubspec.yaml", "pubspec.lock",
    "tsconfig.json", ".eslintrc", ".eslintrc.json", ".eslintrc.js",
    ".prettierrc", ".prettierrc.json", ".prettierrc.js",
    ".babelrc", "babel.config.js", "jest.config.js", "jest.config.ts",
    "vitest.config.ts", "vite.config.ts", "next.config.js", "next.config.ts",
    "alembic.ini", "mypy.ini", ".flake8", ".ruff.toml", "ruff.toml",
}
)


class FileClassifier:
    """Classifies files into semantic categories based on path and filename patterns.

    Classification is purely structural — no file contents are read.
    Rules are applied in priority order (most specific first).
    """

    def classify(self, relative_path: str, filename: str, extension: str) -> FileClassification:
        """Classify a file.

        Args:
            relative_path: Path relative to repository root (forward slashes preferred).
            filename: The base filename including extension.
            extension: The file extension (e.g., ".py"), may be empty.

        Returns:
            A FileClassification value.
        """
        path_lower = relative_path.replace("\\", "/").lower()
        filename_lower = filename.lower()
        filename_stem_lower = Path(filename).stem.lower()
        ext_lower = extension.lower()

        # 1. Dependency directories (highest exclusion priority)
        if _DEPENDENCY_DIRECTORY_PATTERNS.search(path_lower):
            return FileClassification.DEPENDENCY

        # 2. Generated code directories/files
        if _GENERATED_DIRECTORY_PATTERNS.search(path_lower):
            return FileClassification.GENERATED
        if _GENERATED_FILENAME_PATTERNS.search(filename_lower):
            return FileClassification.GENERATED

        # 3. Test files/directories
        if _TEST_DIRECTORY_PATTERNS.search(path_lower):
            return FileClassification.TEST
        if _TEST_FILENAME_PATTERNS.search(filename_lower):
            return FileClassification.TEST

        # 4. Documentation
        if ext_lower in _DOCUMENTATION_EXTENSIONS:
            return FileClassification.DOCUMENTATION
        if filename_stem_lower in _DOCUMENTATION_FILENAMES:
            return FileClassification.DOCUMENTATION

        # 5. Assets
        if ext_lower in _ASSET_EXTENSIONS:
            return FileClassification.ASSET

        # 6. Configuration
        if filename_lower in _CONFIGURATION_FILENAMES:
            return FileClassification.CONFIGURATION
        if ext_lower in _CONFIGURATION_EXTENSIONS:
            return FileClassification.CONFIGURATION

        # 7. Source code — any file with an extension that isn't caught above
        if extension:
            return FileClassification.SOURCE

        # 8. Unknown
        return FileClassification.UNKNOWN

    def is_test_file(self, relative_path: str, filename: str) -> bool:
        """Quick check if a file is a test file."""
        path_lower = relative_path.replace("\\", "/").lower()
        return bool(
            _TEST_DIRECTORY_PATTERNS.search(path_lower)
            or _TEST_FILENAME_PATTERNS.search(filename.lower())
        )
