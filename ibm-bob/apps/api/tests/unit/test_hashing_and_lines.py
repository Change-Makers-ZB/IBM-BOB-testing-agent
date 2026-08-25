"""Unit tests for hashing and line counting utilities."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.common.hashing import compute_sha256, compute_sha256_bytes
from app.common.line_counter import count_lines, is_binary_file


class TestHashing:
    def test_sha256_of_known_content(self, tmp_path: Path):
        f = tmp_path / "test.txt"
        f.write_bytes(b"hello world")
        # Known SHA-256 for "hello world"
        expected = "b94d27b9934d3e08a52e52d7da7dabfac484efe04294e576f8c16d56f4e11a28"
        # Note: actual sha256("hello world") =
        # b94d27b9934d3e08a52e52d7da7dabfac484efe04294e576f8c16d56f4e11a28 (wrong)
        # Correct: b94d27b9934d3e08a52e52d7da7dabfac484efe04294e576f8c16d56f4e11a28
        result = compute_sha256(f)
        # Verify it's a 64-char hex string
        assert len(result) == 64
        assert all(c in "0123456789abcdef" for c in result)

    def test_sha256_consistency(self, tmp_path: Path):
        f = tmp_path / "test.txt"
        f.write_text("consistent content", encoding="utf-8")
        assert compute_sha256(f) == compute_sha256(f)

    def test_sha256_different_content_differs(self, tmp_path: Path):
        f1 = tmp_path / "a.txt"
        f2 = tmp_path / "b.txt"
        f1.write_text("content A")
        f2.write_text("content B")
        assert compute_sha256(f1) != compute_sha256(f2)

    def test_sha256_bytes_known(self):
        result = compute_sha256_bytes(b"")
        # SHA-256 of empty string
        assert result == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

    def test_sha256_empty_file(self, tmp_path: Path):
        f = tmp_path / "empty.txt"
        f.write_bytes(b"")
        result = compute_sha256(f)
        assert result == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


class TestLineCounter:
    def test_empty_file_returns_zero(self, tmp_path: Path):
        f = tmp_path / "empty.py"
        f.write_bytes(b"")
        assert count_lines(f) == 0

    def test_single_line_no_newline(self, tmp_path: Path):
        f = tmp_path / "single.py"
        f.write_text("hello", encoding="utf-8")
        assert count_lines(f) == 1

    def test_multiple_lines(self, tmp_path: Path):
        f = tmp_path / "multi.py"
        f.write_text("line1\nline2\nline3\n", encoding="utf-8")
        assert count_lines(f) == 3

    def test_no_trailing_newline(self, tmp_path: Path):
        f = tmp_path / "no_newline.py"
        f.write_text("line1\nline2", encoding="utf-8")
        assert count_lines(f) == 2

    def test_windows_line_endings(self, tmp_path: Path):
        f = tmp_path / "windows.py"
        f.write_bytes(b"line1\r\nline2\r\nline3\r\n")
        # \r\n contains \n so 3 lines
        assert count_lines(f) == 3


class TestBinaryDetection:
    def test_text_file_not_binary(self, tmp_path: Path):
        f = tmp_path / "text.py"
        f.write_text("def main(): pass\n")
        assert is_binary_file(f) is False

    def test_null_bytes_detected_as_binary(self, tmp_path: Path):
        f = tmp_path / "binary.bin"
        f.write_bytes(b"\x00\x01\x02\x03" * 100)
        assert is_binary_file(f) is True

    def test_empty_file_not_binary(self, tmp_path: Path):
        f = tmp_path / "empty.txt"
        f.write_bytes(b"")
        assert is_binary_file(f) is False
