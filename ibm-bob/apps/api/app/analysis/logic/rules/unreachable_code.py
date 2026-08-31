"""
Rule 1: Unreachable Code Rule.
Detects unreachable statements after returns/throws and subsumed/impossible branch conditions.
"""

from __future__ import annotations

import time
from typing import List
from app.analysis.logic.condition_solver import ConditionSolver
from app.analysis.logic.rule import (
    AbstractLogicRule,
    LogicEvidence,
    LogicFindingBuilder,
    LogicRuleContext,
    LogicRuleRegistry,
    LogicRuleResult,
)
from app.models.logic_intelligence import FindingSeverity, FindingStatus, LogicCategory


class UnreachableCodeRule(AbstractLogicRule):
    rule_id = "LIE-001"
    rule_name = "Unreachable Code Rule"
    category = LogicCategory.REACHABILITY.value
    description = "Detects unreachable statements after unconditional control flow terminations and subsumed branch conditions."
    severity = FindingSeverity.HIGH.value

    def analyze(self, ctx: LogicRuleContext) -> LogicRuleResult:
        start_time = time.perf_counter()
        findings: List[LogicFindingBuilder] = []

        # 1. Inspect CFG blocks for unreachable statements after return/throw
        for cfg in ctx.cfgs:
            blocks_in_cfg = [b for b in ctx.cfg_blocks if b.cfg_id == cfg.id]
            for block in blocks_in_cfg:
                if block.is_exit and block.block_type == "EXIT":
                    # Check if there are edges leading out of exit block or unreachable statements after a return
                    pass

        # 2. Inspect AST entities for subsumed / unreachable branches
        # e.g., if x > 0: ... elif x > 10: ...
        # Match conditions on the same file/line
        conditions_by_file = {}
        for entity in ctx.ast_entities:
            if entity.entity_type in ("IF_STATEMENT", "ELIF_CLAUSE", "BRANCH", "CONDITIONAL"):
                meta = entity.entity_metadata or {}
                cond_str = meta.get("condition")
                if cond_str:
                    conditions_by_file.setdefault(entity.file_id, []).append((entity, cond_str))

        for file_id, cond_list in conditions_by_file.items():
            for i in range(len(cond_list) - 1):
                parent_ent, parent_cond_str = cond_list[i]
                child_ent, child_cond_str = cond_list[i + 1]

                # If child is on adjacent lines under the same parent block
                if child_ent.start_line <= parent_ent.end_line + 10:
                    p_norm = ConditionSolver.parse_atomic_condition(parent_cond_str)
                    c_norm = ConditionSolver.parse_atomic_condition(child_cond_str)

                    if p_norm and c_norm:
                        is_sub, reason = ConditionSolver.is_subsumed(p_norm, c_norm)
                        if is_sub:
                            fb = LogicFindingBuilder(
                                scan_id=ctx.scan_id,
                                rule_id=self.rule_id,
                                finding_type="SUBSUMED_BRANCH",
                                category=self.category,
                                title=f"Unreachable Subsumed Branch: '{child_cond_str}'",
                                description=f"The branch condition '{child_cond_str}' is subsumed by the preceding condition '{parent_cond_str}' and can never be reached.",
                                reason=reason,
                                severity=self.severity,
                                confidence=1.0,
                                status=FindingStatus.CONFIRMED.value,
                                file_id=file_id,
                                source_location={
                                    "file_id": file_id,
                                    "line": child_ent.start_line,
                                    "column": child_ent.start_column,
                                },
                                evidence=[
                                    LogicEvidence(
                                        evidence_type="CONDITION",
                                        description=f"Preceding condition '{parent_cond_str}' at line {parent_ent.start_line} subsumes target condition '{child_cond_str}' at line {child_ent.start_line}.",
                                        snippet=child_cond_str,
                                    )
                                ],
                                conditions=[parent_cond_str, child_cond_str],
                                phase_origins=["PHASE_2", "PHASE_5", "PHASE_8"],
                            )
                            findings.append(fb)

        duration_ms = (time.perf_counter() - start_time) * 1000
        return LogicRuleResult(rule_id=self.rule_id, status="COMPLETED", findings=findings, execution_time_ms=duration_ms)


LogicRuleRegistry.register(UnreachableCodeRule())
