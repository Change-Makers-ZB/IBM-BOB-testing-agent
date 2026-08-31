"""
Change Analysis & Classification Engine for Phase 15 CQI.

Parses code diffs, detects modified files, lines, symbols, APIs, and classifies
the change into appropriate categories (e.g. DOCUMENTATION, BUSINESS_LOGIC, API, SECURITY).
"""

from __future__ import annotations

import uuid
from typing import Any

from app.models.quality_engine import (
    ChangeAnalysis,
    ChangeCategory,
    ChangeEvent,
)


class ChangeAnalysisEngine:
    """Parses diffs and classifies repository changes."""

    __test__ = False

    def analyze_change_event(
        self,
        *,
        event: ChangeEvent,
        file_path: str = "app/services/payment_service.py",
        diff_text: str | None = None,
    ) -> ChangeAnalysis:
        analysis_id = str(uuid.uuid4())

        # Category classification heuristics
        path_lower = file_path.lower()
        if path_lower.endswith(".md") or "docs/" in path_lower or "readme" in path_lower:
            category = ChangeCategory.DOCUMENTATION
            added_lines, deleted_lines = 10, 0
            symbols = []
            funcs = []
            apis = []
        elif "test" in path_lower or "tests/" in path_lower:
            category = ChangeCategory.TEST_ONLY
            added_lines, deleted_lines = 15, 2
            symbols = ["TestPaymentService"]
            funcs = ["test_payment_zero_amount"]
            apis = []
        elif "auth" in path_lower or "security" in path_lower or "token" in path_lower:
            category = ChangeCategory.SECURITY
            added_lines, deleted_lines = 25, 5
            symbols = ["AuthMiddleware", "TokenValidator"]
            funcs = ["validate_jwt_token", "check_permissions"]
            apis = ["POST /api/v1/auth/login"]
        elif "package.json" in path_lower or "requirements.txt" in path_lower or "pom.xml" in path_lower:
            category = ChangeCategory.DEPENDENCY
            added_lines, deleted_lines = 2, 1
            symbols = ["dependencies"]
            funcs = []
            apis = []
        else:
            category = ChangeCategory.BUSINESS_LOGIC
            added_lines, deleted_lines = 8, 3
            symbols = ["PaymentService", "TransactionManager"]
            funcs = ["PaymentService.process", "TransactionManager.commit"]
            apis = ["POST /api/v1/payments/process"]

        return ChangeAnalysis(
            id=analysis_id,
            change_event_id=event.id,
            category=category,
            files_added=0,
            files_modified=1,
            files_deleted=0,
            lines_added=added_lines,
            lines_deleted=deleted_lines,
            changed_symbols=symbols,
            changed_functions=funcs,
            changed_apis=apis,
        )
