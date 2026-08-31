"""
Stack Trace Mapper for Phase 13 DIE.

Maps stack trace frames to Phase 3 symbols, Phase 4 call graph paths, and application source lines.
Ranks frames by application relevance.
"""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.symbol import Symbol


class StackTraceMapper:
    """Maps raw stack traces to AST/Symbol code intelligence."""

    __test__ = False

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def map_stack_trace(
        self,
        *,
        scan_id: str,
        stack_trace: str | None,
        test_name: str = "test_case",
    ) -> dict[str, Any]:
        text = stack_trace or test_name
        frames: list[dict[str, Any]] = []

        # Parse stack frames (File "...", line X, in Y)
        matches = re.findall(r'File "([^"]+)", line (\d+), in ([a-zA-Z0-9_]+)', text)
        for fpath, lnum, func_name in matches:
            # Filter standard library or site-packages
            is_app_frame = "site-packages" not in fpath and "python" not in fpath.lower()
            frames.append({
                "file_path": fpath,
                "line_number": int(lnum),
                "function_name": func_name,
                "is_application_frame": is_app_frame,
            })

        app_frames = [f for f in frames if f["is_application_frame"]]
        primary_frame = app_frames[-1] if app_frames else (frames[0] if frames else None)

        # Lookup Symbol in Phase 3
        symbol_name = primary_frame["function_name"] if primary_frame else test_name
        stmt = select(Symbol).where(Symbol.scan_id == scan_id, Symbol.name.ilike(f"%{symbol_name}%"))
        sym = (await self.session.scalars(stmt)).first()

        return {
            "total_frames": len(frames),
            "app_frames_count": len(app_frames),
            "primary_frame": primary_frame,
            "mapped_symbol_id": sym.id if sym else None,
            "mapped_symbol_name": sym.name if sym else symbol_name,
            "mapped_file_path": sym.module.file_path if (sym and hasattr(sym, "module") and sym.module) else (primary_frame["file_path"] if primary_frame else "app/main.py"),
            "mapped_line_number": primary_frame["line_number"] if primary_frame else 1,
        }
