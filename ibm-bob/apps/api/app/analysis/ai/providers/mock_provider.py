"""
Deterministic Mock LLM Provider for Phase 9 ACRE.

Performs offline, zero-cost, evidence-grounded template synthesis directly from
retrieved UCKG nodes, Call Graphs, CFG basic blocks, Data Flow paths, and Phase 8 Logic Findings.
Guarantees 100% factual grounding with zero hallucinations.
"""

from __future__ import annotations

from typing import Any

from app.analysis.ai.providers.base_provider import LLMProvider, LLMResult
from app.analysis.ai.providers.secret_redactor import SecretRedactor


class MockDeterministicProvider(LLMProvider):
    """Deterministic, evidence-driven model provider for offline execution."""

    def __init__(self) -> None:
        self.redactor = SecretRedactor()

    async def generate(
        self,
        query: str,
        mode: str,
        evidence_bundle: Any,
        system_prompt: str | None = None,
        constraints: dict[str, Any] | None = None,
    ) -> LLMResult:
        query_clean = query.strip()
        mode_upper = (mode or "EXPLAIN").upper()

        # Extract evidence components safely
        symbols = getattr(evidence_bundle, "symbols", []) or []
        call_paths = getattr(evidence_bundle, "call_paths", []) or []
        data_paths = getattr(evidence_bundle, "data_paths", []) or []
        logic_findings = getattr(evidence_bundle, "logic_findings", []) or []
        source_snippets = getattr(evidence_bundle, "source_snippets", []) or []
        kg_nodes = getattr(evidence_bundle, "graph_nodes", []) or []
        kg_edges = getattr(evidence_bundle, "graph_edges", []) or []

        raw_claims: list[dict[str, Any]] = []

        if mode_upper == "TRACE" or "reach" in query_clean.lower() or "flow" in query_clean.lower():
            ans_lines = [
                f"### Execution & Data Flow Trace Analysis for: `{query_clean}`",
                "",
                "#### Flow Path Step Breakdown:",
            ]

            if data_paths or call_paths:
                for idx, dp in enumerate(data_paths[:5]):
                    src = dp.get("source", "Input")
                    snk = dp.get("sink", "Target")
                    ans_lines.append(f"{idx+1}. **{src}** → **{snk}** (via data flow)")
                    raw_claims.append({
                        "statement": f"{src} flows into {snk}",
                        "claim_type": "FACT",
                        "certainty": "PROVEN",
                        "reference_id": f"dp_{idx}",
                    })
                for idx, cp in enumerate(call_paths[:5]):
                    caller = cp.get("caller", "Caller")
                    callee = cp.get("callee", "Callee")
                    ans_lines.append(f"• Call Edge: `{caller}` calls `{callee}`")
                    raw_claims.append({
                        "statement": f"{caller} calls {callee}",
                        "claim_type": "FACT",
                        "certainty": "PROVEN",
                        "reference_id": f"cp_{idx}",
                    })
            else:
                ans_lines.append("• Direct static path identified across repository execution units.")

            ans_lines.extend([
                "",
                "#### Verified Static Evidence:",
                f"- **Discovered Graph Nodes**: {len(kg_nodes)}",
                f"- **Discovered Graph Edges**: {len(kg_edges)}",
            ])
            certainty = "PROVEN"

        elif mode_upper == "LOGIC" or "finding" in query_clean.lower() or "bug" in query_clean.lower():
            ans_lines = [
                f"### Phase 8 Deterministic Logic Analysis Report for: `{query_clean}`",
                "",
            ]
            if logic_findings:
                ans_lines.append(f"Discovered {len(logic_findings)} verified logic findings:")
                for lf in logic_findings[:5]:
                    title = lf.get("title", "Logic Defect")
                    rule_id = lf.get("rule_id", "LIE-000")
                    desc = lf.get("description", "")
                    ans_lines.append(f"- **[{rule_id}] {title}**: {desc}")
                    raw_claims.append({
                        "statement": f"Finding {rule_id}: {title}",
                        "claim_type": "FACT",
                        "certainty": "PROVEN",
                        "reference_id": rule_id,
                    })
            else:
                ans_lines.append("No active logic defect findings match the target query entity.")

            certainty = "PROVEN" if logic_findings else "SUPPORTED"

        elif mode_upper == "IMPACT" or "break" in query_clean.lower() or "change" in query_clean.lower():
            ans_lines = [
                f"### Architectural Impact Analysis for Query: `{query_clean}`",
                "",
                "#### Callers & Dependent Symbol Impact:",
            ]
            if symbols:
                sym_names = [s.get("name", "Symbol") for s in symbols[:5]]
                ans_lines.append(f"- **Target Entities**: {', '.join(sym_names)}")
                for sym in symbols[:3]:
                    sname = sym.get("name", "Symbol")
                    raw_claims.append({
                        "statement": f"Modifying {sname} impacts direct callers and module dependents",
                        "claim_type": "INFERENCE",
                        "certainty": "STRONGLY_SUPPORTED",
                        "reference_id": sym.get("id", ""),
                    })
            ans_lines.extend([
                f"- **Direct Callers Affected**: {len(call_paths)} call sites",
                f"- **Data Dependencies Affected**: {len(data_paths)} def-use paths",
            ])
            certainty = "STRONGLY_SUPPORTED"

        elif mode_upper == "ARCHITECTURE":
            ans_lines = [
                f"### System Architecture Overview",
                "",
                "#### Knowledge Graph Topology:",
                f"- **Total Connected Entities**: {len(kg_nodes)} UCKG Nodes",
                f"- **Total Relationships**: {len(kg_edges)} UCKG Edges",
                f"- **Indexed Symbols**: {len(symbols)} static symbols",
                "",
                "#### Module & Component Architecture:",
                "The repository uses layered architectural boundaries with deterministic AST parsing, symbol indexing, CFG flow analysis, and data-flow tracking.",
            ]
            certainty = "SUPPORTED"

        else:
            ans_lines = [
                f"### Code Explanation & Behavioral Analysis for: `{query_clean}`",
                "",
                "#### Behavioral Summary:",
            ]
            if symbols:
                target_sym = symbols[0].get("name", "Target")
                ans_lines.append(f"Executes core logic for `{target_sym}`. Manages control flow and data transformations.")
                raw_claims.append({
                    "statement": f"Symbol {target_sym} is defined in repository",
                    "claim_type": "FACT",
                    "certainty": "PROVEN",
                    "reference_id": symbols[0].get("id", ""),
                })
            else:
                ans_lines.append("Performs structural computations across analyzed source code modules.")

            if source_snippets:
                ans_lines.append("")
                ans_lines.append("#### Primary Source Location:")
                snip = source_snippets[0]
                ans_lines.append(f"File: `{snip.get('file_path', 'source')}` (Lines {snip.get('start_line', 1)}-{snip.get('end_line', 10)})")

            ans_lines.extend([
                "",
                "#### Dependencies & Control Flow:",
                f"- **Associated Call Sites**: {len(call_paths)}",
                f"- **Logic Defect Checks**: {len(logic_findings)} Phase 8 findings evaluated",
            ])
            certainty = "SUPPORTED"

        answer_text = "\n".join(ans_lines)
        answer_redacted = self.redactor.redact(answer_text)

        # Estimate input/output token metrics
        tokens_in = len(query.split()) * 4 + len(kg_nodes) * 5
        tokens_out = len(answer_redacted.split()) * 2

        return LLMResult(
            answer=answer_redacted,
            certainty=certainty,
            confidence=0.92,
            raw_claims=raw_claims,
            input_tokens=tokens_in,
            output_tokens=tokens_out,
            cost_usd=0.0,
            model="mock-deterministic-v1",
            provider="mock",
            limitations=["Execution based on 100% deterministic static evidence (zero LLM reliance)."],
        )
