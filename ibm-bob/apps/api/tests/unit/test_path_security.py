"""
Unit tests for path security utilities.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from app.common.exceptions import InvalidRepositoryError, PathTraversalError
from app.common.security import (
    is_safe_path,
    is_symlink_safe,
    resolve_safe_path,
    validate_repository_root,
)


class TestResolvedSafePath:
    def test_safe_relative_path_resolves(self, tmp_path: Path):
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "main.py").touch()
        result = resolve_safe_path(tmp_path, "src/main.py")
        assert result.exists()
        assert "main.py" in str(result)

    def test_path_traversal_raises(self, tmp_path: Path):
        with pytest.raises(PathTraversalError):
            resolve_safe_path(tmp_path, "../../etc/passwd")

    def test_null_byte_raises(self, tmp_path: Path):
        with pytest.raises(PathTraversalError):
            resolve_safe_path(tmp_path, "file\x00name.py")

    def test_normal_subdirectory_is_safe(self, tmp_path: Path):
        sub = tmp_path / "a" / "b" / "c"
        sub.mkdir(parents=True)
        result = resolve_safe_path(tmp_path, "a/b/c")
        assert result == sub.resolve()


class TestIsSafePath:
    def test_child_is_safe(self, tmp_path: Path):
        child = tmp_path / "src" / "main.py"
        assert is_safe_path(tmp_path, child) is True

    def test_parent_is_not_safe(self, tmp_path: Path):
        parent = tmp_path.parent
        assert is_safe_path(tmp_path, parent) is False

    def test_sibling_is_not_safe(self, tmp_path: Path):
        sibling = tmp_path.parent / "other_dir"
        assert is_safe_path(tmp_path, sibling) is False


class TestValidateRepositoryRoot:
    def test_valid_directory_returns_path(self, tmp_path: Path):
        result = validate_repository_root(str(tmp_path))
        assert result == tmp_path.resolve()

    def test_nonexistent_path_raises(self, tmp_path: Path):
        with pytest.raises(InvalidRepositoryError, match="does not exist"):
            validate_repository_root(str(tmp_path / "nonexistent"))

    def test_file_path_raises(self, tmp_path: Path):
        f = tmp_path / "file.txt"
        f.touch()
        with pytest.raises(InvalidRepositoryError, match="not a directory"):
            validate_repository_root(str(f))
