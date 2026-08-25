"""
Exclusion Engine — determines which paths should be excluded from scanning.

Exclusion rules are configurable and not hardcoded throughout the system.
The ExclusionEngine is the single source of truth for path filtering.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ExclusionRule:
    """A single configurable exclusion rule.

    Attributes:
        pattern: Glob-like pattern or regex to match against path segments.
        is_regex: If True, pattern is treated as a regex.
        description: Human-readable reason for this exclusion.
    """

    pattern: str
    is_regex: bool = False
    description: str = ""

    def __post_init__(self) -> None:
        if self.is_regex:
            self._compiled = re.compile(self.pattern, re.IGNORECASE)
        else:
            self._compiled = None

    def matches_segment(self, segment: str) -> bool:
        """Return True if this rule matches the given path segment."""
        if self.is_regex and self._compiled:
            return bool(self._compiled.search(segment))
        return segment.lower() == self.pattern.lower()

    def matches_path(self, path: str) -> bool:
        """Return True if any segment in the path matches this rule."""
        segments = path.replace("\\", "/").split("/")
        return any(self.matches_segment(s) for s in segments if s)


@dataclass
class ExclusionPolicy:
    """A collection of ExclusionRules.

    Policies can be composed (user rules + default rules).
    """

    rules: list[ExclusionRule] = field(default_factory=list)
    name: str = "default"

    def add_rule(self, rule: ExclusionRule) -> None:
        self.rules.append(rule)

    def should_exclude(self, relative_path: str) -> bool:
        """Return True if the path matches ANY rule in this policy."""
        return any(rule.matches_path(relative_path) for rule in self.rules)


def build_default_exclusion_policy() -> ExclusionPolicy:
    """Return the default exclusion policy for repository scanning."""
    policy = ExclusionPolicy(name="default")

    default_excludes = [
        # Version control
        (".git", "Git repository internals"),
        (".hg", "Mercurial repository internals"),
        (".svn", "SVN repository internals"),
        # Package managers
        ("node_modules", "Node.js dependencies"),
        (".pnp", "Yarn Plug'n'Play"),
        # Build outputs
        ("dist", "Distribution build output"),
        ("build", "Build directory"),
        ("out", "Output directory"),
        ("target", "Rust/Java build target"),
        # Framework outputs
        (".next", "Next.js build output"),
        (".nuxt", "Nuxt.js build output"),
        (".output", "Framework build output"),
        (".vercel", "Vercel deployment files"),
        # Python
        ("__pycache__", "Python bytecode cache"),
        (".venv", "Python virtual environment"),
        ("venv", "Python virtual environment"),
        ("env", "Python virtual environment"),
        (".mypy_cache", "mypy cache"),
        (".ruff_cache", "ruff cache"),
        (".pytest_cache", "pytest cache"),
        ("*.egg-info", "Python egg info"),
        # Testing coverage
        ("coverage", "Test coverage output"),
        (".coverage", "Coverage data file"),
        ("htmlcov", "Coverage HTML report"),
        (".nyc_output", "NYC coverage output"),
        # IDE / editor
        (".idea", "JetBrains IDE files"),
        (".vscode", "VS Code settings"),
        (".eclipse", "Eclipse IDE files"),
        # Java / Kotlin
        (".gradle", "Gradle cache"),
        (".m2", "Maven local repository"),
        # Mobile
        ("Pods", "CocoaPods dependencies"),
        ("Carthage", "Carthage dependencies"),
        # Misc caches
        (".cache", "Generic cache directory"),
        (".tmp", "Temporary files"),
        ("tmp", "Temporary files"),
    ]

    for pattern, description in default_excludes:
        policy.add_rule(ExclusionRule(pattern=pattern, description=description))

    return policy


class ExclusionEngine:
    """Applies exclusion policies to filter paths during repository scanning.

    The engine holds one or more ExclusionPolicies and can be queried
    for any path. New policies can be added at runtime.
    """

    def __init__(self, policies: list[ExclusionPolicy] | None = None) -> None:
        if policies is None:
            self._policies = [build_default_exclusion_policy()]
        else:
            self._policies = list(policies)

    def add_policy(self, policy: ExclusionPolicy) -> None:
        """Add an additional exclusion policy."""
        self._policies.append(policy)

    def should_exclude(self, path: Path, base: Path) -> bool:
        """Return True if the given path should be excluded from scanning.

        Args:
            path: Absolute path to check.
            base: Repository root (used to compute relative path).

        Returns:
            True if the path matches any exclusion rule.
        """
        try:
            relative = str(path.relative_to(base))
        except ValueError:
            # Path is outside base — always exclude for safety
            return True

        return any(policy.should_exclude(relative) for policy in self._policies)

    def should_exclude_name(self, name: str) -> bool:
        """Quick check by directory/file name only (no full path context)."""
        return any(
            any(rule.matches_segment(name) for rule in policy.rules)
            for policy in self._policies
        )
