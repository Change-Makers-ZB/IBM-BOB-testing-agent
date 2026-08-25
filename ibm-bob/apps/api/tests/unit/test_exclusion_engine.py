"""
Unit tests for ExclusionEngine.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from app.analysis.exclusion.exclusion_engine import (
    ExclusionEngine,
    ExclusionPolicy,
    ExclusionRule,
    build_default_exclusion_policy,
)


class TestExclusionRule:
    def test_exact_segment_match(self):
        rule = ExclusionRule(pattern="node_modules")
        assert rule.matches_segment("node_modules") is True
        assert rule.matches_segment("src") is False

    def test_case_insensitive_match(self):
        rule = ExclusionRule(pattern="node_modules")
        assert rule.matches_segment("NODE_MODULES") is True
        assert rule.matches_segment("Node_Modules") is True

    def test_path_match_hits_any_segment(self):
        rule = ExclusionRule(pattern=".git")
        assert rule.matches_path("project/.git/HEAD") is True
        assert rule.matches_path("src/main.py") is False

    def test_regex_rule(self):
        rule = ExclusionRule(pattern=r".*\.pyc$", is_regex=True)
        assert rule.matches_segment("main.pyc") is True
        assert rule.matches_segment("main.py") is False


class TestExclusionPolicy:
    def test_empty_policy_excludes_nothing(self):
        policy = ExclusionPolicy()
        assert policy.should_exclude("src/main.py") is False

    def test_policy_with_matching_rule(self):
        policy = ExclusionPolicy()
        policy.add_rule(ExclusionRule(pattern="dist"))
        assert policy.should_exclude("dist/bundle.js") is True
        assert policy.should_exclude("src/main.py") is False


class TestExclusionEngine:
    def setup_method(self):
        self.engine = ExclusionEngine()

    def test_node_modules_excluded(self, tmp_path: Path):
        nm = tmp_path / "node_modules" / "react"
        nm.mkdir(parents=True)
        file = nm / "index.js"
        file.touch()
        assert self.engine.should_exclude(file, tmp_path) is True

    def test_git_excluded(self, tmp_path: Path):
        git = tmp_path / ".git" / "HEAD"
        git.parent.mkdir()
        git.touch()
        assert self.engine.should_exclude(git, tmp_path) is True

    def test_venv_excluded(self, tmp_path: Path):
        venv = tmp_path / ".venv" / "lib" / "python.py"
        venv.parent.mkdir(parents=True)
        venv.touch()
        assert self.engine.should_exclude(venv, tmp_path) is True

    def test_source_file_not_excluded(self, tmp_path: Path):
        src = tmp_path / "src" / "main.py"
        src.parent.mkdir()
        src.touch()
        assert self.engine.should_exclude(src, tmp_path) is False

    def test_pycache_excluded(self, tmp_path: Path):
        cache = tmp_path / "__pycache__" / "main.cpython-312.pyc"
        cache.parent.mkdir()
        cache.touch()
        assert self.engine.should_exclude(cache, tmp_path) is True

    def test_dist_excluded(self, tmp_path: Path):
        dist = tmp_path / "dist" / "bundle.js"
        dist.parent.mkdir()
        dist.touch()
        assert self.engine.should_exclude(dist, tmp_path) is True

    def test_path_outside_base_always_excluded(self, tmp_path: Path):
        outside = Path("/etc/passwd")
        assert self.engine.should_exclude(outside, tmp_path) is True

    def test_should_exclude_name_quick_check(self):
        assert self.engine.should_exclude_name("node_modules") is True
        assert self.engine.should_exclude_name(".git") is True
        assert self.engine.should_exclude_name("src") is False

    def test_custom_policy_can_be_added(self, tmp_path: Path):
        custom_policy = ExclusionPolicy(name="custom")
        custom_policy.add_rule(ExclusionRule(pattern="private"))
        self.engine.add_policy(custom_policy)

        private_file = tmp_path / "private" / "secrets.txt"
        private_file.parent.mkdir()
        private_file.touch()
        assert self.engine.should_exclude(private_file, tmp_path) is True
