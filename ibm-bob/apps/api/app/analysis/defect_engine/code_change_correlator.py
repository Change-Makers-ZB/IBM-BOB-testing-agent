"""
Code Change Correlator for Phase 13 DIE.

Correlates failed test symbols against recent code commits/changes.
Calculates suspect scores and identifies REGRESSION_DEFECT candidates.
"""

from __future__ import annotations

from typing import Any


class CodeChangeCorrelator:
    """Correlates failure outcomes with code revision changes."""

    __test__ = False

    def correlate_change(
        self,
        *,
        symbol_name: str,
        file_path: str,
        previous_passed: bool = True,
        changed_files: list[str] | None = None,
    ) -> dict[str, Any]:
        changed_list = changed_files or [file_path, "app/main.py"]
        file_is_changed = any(file_path.endswith(cf) or cf.endswith(file_path) for cf in changed_list)

        is_regression = previous_passed and file_is_changed
        suspect_score = 0.95 if is_regression else (0.75 if file_is_changed else 0.40)

        return {
            "symbol_name": symbol_name,
            "file_path": file_path,
            "file_is_changed": file_is_changed,
            "is_regression": is_regression,
            "suspect_score": suspect_score,
            "reason": (
                f"Symbol `{symbol_name}` in `{file_path}` was modified in current revision "
                f"and test previously passed (Regression Suspect Score: {suspect_score:.2f})."
                if is_regression else f"File `{file_path}` was involved in test failure."
            ),
        }
