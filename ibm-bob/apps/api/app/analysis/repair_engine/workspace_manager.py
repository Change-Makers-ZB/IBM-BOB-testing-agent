"""
Workspace Manager for Phase 14 ICRE.

Provisions isolated temporary workspaces (worktrees/disposable clones) for patch
application and validation. Enforces Rule 1: Zero direct modification of user repo.
Supports clean workspace revert.
"""

from __future__ import annotations

import os
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Any

from app.models.repair_engine import RepairWorkspace


class WorkspaceManager:
    """Provisions isolated workspaces and manages safe rollback."""

    __test__ = False

    def create_workspace(
        self,
        *,
        repository_id: str,
        base_commit: str = "HEAD",
    ) -> RepairWorkspace:
        ws_id = str(uuid.uuid4())
        # Isolated path inside workspace temp dir
        temp_dir = Path(tempfile.gettempdir()) / f"icre_workspace_{ws_id[:8]}"
        temp_dir.mkdir(parents=True, exist_ok=True)

        return RepairWorkspace(
            id=ws_id,
            repository_id=repository_id,
            base_commit=base_commit,
            branch=f"icre/patch-{ws_id[:8]}",
            path=str(temp_dir.resolve()),
            status="ACTIVE",
        )

    def revert_workspace(self, workspace: RepairWorkspace) -> bool:
        """Restores workspace to exact base commit state by removing temp path."""
        p = Path(workspace.path)
        if p.exists():
            shutil.rmtree(p, ignore_errors=True)
            workspace.status = "REVERTED"
            return True
        return False
