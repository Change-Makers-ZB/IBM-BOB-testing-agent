"""
CSV Report Generator for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

import csv
import io

from app.reports.engine.definitions import UniversalPhaseReportData


class CsvReportGenerator:
    """Generates structured CSV exports for tabular report data."""

    @classmethod
    def generate_capabilities_csv(cls, report_data: UniversalPhaseReportData) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Capability ID", "Capability Name", "Status", "Required", "Evidence Count", "Test Count", "Notes"])
        for c in report_data.capabilities:
            status_str = c.status.value if hasattr(c.status, "value") else str(c.status)
            writer.writerow([c.capability_id, c.name, status_str, "Yes" if c.required else "No", c.evidence_count, c.test_count, c.notes])
        return output.getvalue()

    @classmethod
    def generate_apis_csv(cls, report_data: UniversalPhaseReportData) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Method", "Path", "Purpose", "Status", "Authentication", "Tests"])
        for api in report_data.api_endpoints:
            status_str = api.status.value if hasattr(api.status, "value") else str(api.status)
            writer.writerow([api.method, api.path, api.purpose, status_str, "Yes" if api.authentication else "No", api.tests])
        return output.getvalue()

    @classmethod
    def generate_artifacts_csv(cls, report_data: UniversalPhaseReportData) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Artifact Name", "Type", "Status", "Size Bytes", "Location", "Version", "Checksum SHA256"])
        for art in report_data.artifacts:
            writer.writerow([art.name, art.type, art.status, art.size_bytes, art.location, art.version, art.checksum_sha256])
        return output.getvalue()

    @classmethod
    def generate_combined_csv(cls, report_data: UniversalPhaseReportData) -> str:
        """Combines capabilities, APIs, artifacts, and phase-specific data into a multi-section CSV document."""
        output = io.StringIO()
        writer = csv.writer(output)

        status_str = report_data.status.value if hasattr(report_data.status, "value") else str(report_data.status)
        writer.writerow([f"IBM BOB Phase {report_data.phase_number:02d} Summary Report"])
        writer.writerow(["Phase Name", report_data.phase_name])
        writer.writerow(["Status", status_str])
        writer.writerow(["Overall Completion Score", f"{report_data.completion.overall}%"])
        writer.writerow(["Generated At", report_data.generated_at])
        writer.writerow([])

        p_data = report_data.phase_specific_data or {}

        # Phase 01 Specific Tables
        if report_data.phase_number == 1 and "statistics" in p_data:
            stats = p_data.get("statistics", {})
            writer.writerow(["SECTION: REPOSITORY STATISTICS"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Files", stats.get("total_files", 0)])
            writer.writerow(["Source Files", stats.get("source_files", 0)])
            writer.writerow(["Test Files", stats.get("test_files", 0)])
            writer.writerow(["Configuration Files", stats.get("configuration_files", 0)])
            writer.writerow(["Documentation Files", stats.get("documentation_files", 0)])
            writer.writerow(["Binary Files", stats.get("binary_files", 0)])
            writer.writerow(["Total Lines", stats.get("total_lines", 0)])
            writer.writerow(["Total Bytes", stats.get("total_bytes", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: POLYGLOT LANGUAGES"])
            writer.writerow(["Language", "File Count", "Line Count", "Share Percentage", "Parser Supported"])
            for l in p_data.get("languages", []):
                writer.writerow([l.get("language"), l.get("file_count"), l.get("line_count"), f"{l.get('percentage')}%", "Yes" if l.get("parser_supported") else "No"])
            writer.writerow([])

            writer.writerow(["SECTION: DETECTED FRAMEWORKS"])
            writer.writerow(["Framework Name", "Language", "Version", "Evidence File"])
            for fw in p_data.get("frameworks", []):
                writer.writerow([fw.get("name"), fw.get("language"), fw.get("version"), fw.get("evidence")])
            writer.writerow([])

            writer.writerow(["SECTION: SECRET SAFETY & REDACTION"])
            writer.writerow(["File Path", "Field Name", "Redaction Status", "Sanitized Value"])
            for sec in p_data.get("secret_findings", []):
                writer.writerow([sec.get("file"), sec.get("field"), sec.get("status"), sec.get("value")])
            writer.writerow([])

        # Phase 02 Specific Tables
        elif report_data.phase_number == 2 and "parsing_summary" in p_data:
            ps = p_data.get("parsing_summary", {})
            p_inv = p_data.get("parser_inventory", [])
            st_stats = p_data.get("structural_stats", {})
            classes = p_data.get("extracted_classes", [])
            errs = p_data.get("parse_errors", [])

            writer.writerow(["SECTION: PARSING SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Source Files", ps.get("total_source_files", 0)])
            writer.writerow(["Parser Supported Files", ps.get("parser_supported_files", 0)])
            writer.writerow(["Parsed Successfully", ps.get("parsed_successfully", 0)])
            writer.writerow(["Parsed With Errors", ps.get("parsed_with_errors", 0)])
            writer.writerow(["Unsupported Files", ps.get("unsupported_files", 0)])
            writer.writerow(["Parse Failed", ps.get("parse_failed", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: PARSER INVENTORY"])
            writer.writerow(["Language", "Parser Name", "Version", "Grammar Version", "Status"])
            for pi in p_inv:
                writer.writerow([pi.get("language"), pi.get("parser"), pi.get("version"), pi.get("grammar_version"), pi.get("status")])
            writer.writerow([])

            writer.writerow(["SECTION: STRUCTURAL AST INVENTORY"])
            writer.writerow(["Category", "Count"])
            writer.writerow(["Total AST Nodes", st_stats.get("total_ast_nodes", 0)])
            writer.writerow(["Classes", st_stats.get("classes_count", 0)])
            writer.writerow(["Interfaces", st_stats.get("interfaces_count", 0)])
            writer.writerow(["Enums", st_stats.get("enums_count", 0)])
            writer.writerow(["Functions", st_stats.get("functions_count", 0)])
            writer.writerow(["Methods", st_stats.get("methods_count", 0)])
            writer.writerow(["Imports", st_stats.get("imports_count", 0)])
            writer.writerow(["Exports", st_stats.get("exports_count", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: EXTRACTED CLASSES"])
            writer.writerow(["Class Name", "File Path", "Line Span", "Visibility", "Methods Count"])
            for cl in classes:
                writer.writerow([cl.get("name"), cl.get("file"), cl.get("line"), cl.get("visibility"), cl.get("methods_count")])
            writer.writerow([])

            if errs:
                writer.writerow(["SECTION: PARSE ERRORS"])
                writer.writerow(["ID", "File Path", "Line", "Column", "Error Code", "Message", "Parser"])
                for e in errs:
                    writer.writerow([e.get("id"), e.get("file"), e.get("line"), e.get("column"), e.get("error_code"), e.get("message"), e.get("parser")])
                writer.writerow([])

        # Phase 03 Specific Tables
        elif report_data.phase_number == 3 and "symbol_summary" in p_data:
            ss = p_data.get("symbol_summary", {})
            s_inv = p_data.get("symbol_inventory", {})
            ref_res = p_data.get("reference_resolution", {})
            scope_an = p_data.get("scope_analysis", {})
            inh_graph = p_data.get("inheritance_graph", {})
            unres = p_data.get("unresolved_references", [])

            writer.writerow(["SECTION: SYMBOL INVENTORY"])
            writer.writerow(["Category", "Count"])
            writer.writerow(["Total Indexed Symbols", ss.get("total_symbols", 0)])
            writer.writerow(["Symbol Definitions", ss.get("definitions", 0)])
            writer.writerow(["Symbol References", ss.get("references", 0)])
            writer.writerow(["Classes", s_inv.get("classes", 0)])
            writer.writerow(["Interfaces", s_inv.get("interfaces", 0)])
            writer.writerow(["Functions", s_inv.get("functions", 0)])
            writer.writerow(["Methods", s_inv.get("methods", 0)])
            writer.writerow(["Variables", s_inv.get("variables", 0)])
            writer.writerow(["Parameters", s_inv.get("parameters", 0)])
            writer.writerow(["Types", s_inv.get("types", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: REFERENCE RESOLUTION"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total References", ref_res.get("total_references", 0)])
            writer.writerow(["Resolved References", ref_res.get("resolved", 0)])
            writer.writerow(["Partially Resolved", ref_res.get("partially_resolved", 0)])
            writer.writerow(["Ambiguous References", ref_res.get("ambiguous", 0)])
            writer.writerow(["Unresolved References", ref_res.get("unresolved", 0)])
            writer.writerow(["Resolution Coverage Rate (%)", ref_res.get("resolution_coverage_pct", 0.0)])
            writer.writerow([])

            writer.writerow(["SECTION: SCOPE HIERARCHY"])
            writer.writerow(["Scope Level", "Count"])
            writer.writerow(["Global Scopes", scope_an.get("global_scopes", 0)])
            writer.writerow(["Module Scopes", scope_an.get("module_scopes", 0)])
            writer.writerow(["Class Scopes", scope_an.get("class_scopes", 0)])
            writer.writerow(["Function Scopes", scope_an.get("function_scopes", 0)])
            writer.writerow(["Method Scopes", scope_an.get("method_scopes", 0)])
            writer.writerow(["Block Scopes", scope_an.get("block_scopes", 0)])
            writer.writerow(["Maximum Scope Depth", scope_an.get("max_scope_depth", 0)])
            writer.writerow([])

            if unres:
                writer.writerow(["SECTION: UNRESOLVED REFERENCES"])
                writer.writerow(["ID", "File Path", "Line", "Column", "Referenced Symbol", "Failure Reason", "Confidence"])
                for u in unres:
                    writer.writerow([u.get("id"), u.get("file"), u.get("line"), u.get("column"), u.get("referenced_name"), u.get("reason"), u.get("confidence")])
                writer.writerow([])

        # Phase 04 Specific Tables
        elif report_data.phase_number == 4 and "call_graph_summary" in p_data:
            cg_sum = p_data.get("call_graph_summary", {})
            gt = p_data.get("graph_topology", {})
            res_m = p_data.get("resolution_metrics", {})
            hotspots = p_data.get("call_hotspots", [])
            unres_calls = p_data.get("unresolved_calls", [])
            cycles = p_data.get("cycles", [])

            writer.writerow(["SECTION: CALL GRAPH SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Callable Nodes", cg_sum.get("total_callable_nodes", 0)])
            writer.writerow(["Total Call Sites", cg_sum.get("total_call_sites", 0)])
            writer.writerow(["Total Call Edges", cg_sum.get("total_call_edges", 0)])
            writer.writerow(["Resolved Calls", cg_sum.get("resolved_calls", 0)])
            writer.writerow(["Partially Resolved", cg_sum.get("partially_resolved", 0)])
            writer.writerow(["Ambiguous Calls", cg_sum.get("ambiguous_calls", 0)])
            writer.writerow(["Unresolved Calls", cg_sum.get("unresolved_calls", 0)])
            writer.writerow(["Dynamic Calls", cg_sum.get("dynamic_calls", 0)])
            writer.writerow(["External Calls", cg_sum.get("external_calls", 0)])
            writer.writerow(["Resolution Rate (%)", res_m.get("resolution_rate_pct", 0.0)])
            writer.writerow([])

            writer.writerow(["SECTION: GRAPH TOPOLOGY AND METRICS"])
            writer.writerow(["Topology Metric", "Value"])
            writer.writerow(["Max Fan-In", gt.get("max_fan_in", 0)])
            writer.writerow(["Max Fan-Out", gt.get("max_fan_out", 0)])
            writer.writerow(["Avg Fan-In", gt.get("avg_fan_in", 0.0)])
            writer.writerow(["Avg Fan-Out", gt.get("avg_fan_out", 0.0)])
            writer.writerow(["Max Call Depth", gt.get("max_call_depth", 0)])
            writer.writerow(["Cycle Count", gt.get("cycle_count", 0)])
            writer.writerow(["Entry Points", gt.get("entry_point_count", 0)])
            writer.writerow(["Terminal Leaf Callables", gt.get("terminal_leaf_callables", 0)])
            writer.writerow([])

            if hotspots:
                writer.writerow(["SECTION: CALL HOTSPOTS"])
                writer.writerow(["Callable Symbol", "File Path", "Fan-In", "Fan-Out", "Architectural Role"])
                for h in hotspots:
                    writer.writerow([h.get("symbol"), h.get("file"), h.get("fan_in"), h.get("fan_out"), h.get("role")])
                writer.writerow([])

            if unres_calls:
                writer.writerow(["SECTION: UNRESOLVED CALL SITES"])
                writer.writerow(["ID", "File Path", "Line", "Column", "Caller", "Callee Expression", "Failure Reason", "Status"])
                for u in unres_calls:
                    writer.writerow([u.get("id"), u.get("file"), u.get("line"), u.get("column"), u.get("caller"), u.get("callee_expression"), u.get("reason"), u.get("status")])
                writer.writerow([])

        # Phase 05 Specific Tables
        elif report_data.phase_number == 5 and "cfg_summary" in p_data:
            cfg_sum = p_data.get("cfg_summary", {})
            cm = p_data.get("complexity_metrics", {})
            hotspots = p_data.get("complexity_hotspots", [])
            unreachable = p_data.get("unreachable_code_blocks", [])

            writer.writerow(["SECTION: CONTROL FLOW GRAPH SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Control Flow Graphs", cfg_sum.get("total_cfgs", 0)])
            writer.writerow(["Basic Blocks", cfg_sum.get("basic_blocks", 0)])
            writer.writerow(["Control Edges", cfg_sum.get("control_edges", 0)])
            writer.writerow(["Decisions", cfg_sum.get("decisions", 0)])
            writer.writerow(["Branches", cfg_sum.get("branches", 0)])
            writer.writerow(["Loops", cfg_sum.get("loops", 0)])
            writer.writerow(["Return Exits", cfg_sum.get("return_exits", 0)])
            writer.writerow(["Throw Exits", cfg_sum.get("throw_exits", 0)])
            writer.writerow(["Try Blocks", cfg_sum.get("try_blocks", 0)])
            writer.writerow(["Catch Blocks", cfg_sum.get("catch_blocks", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: COMPLEXITY AND RISK METRICS"])
            writer.writerow(["Complexity Metric", "Value"])
            writer.writerow(["Avg Cyclomatic Complexity", cm.get("avg_cyclomatic_complexity", 0.0)])
            writer.writerow(["Max Cyclomatic Complexity", cm.get("max_cyclomatic_complexity", 0)])
            writer.writerow(["Avg Nesting Depth", cm.get("avg_nesting_depth", 0.0)])
            writer.writerow(["Max Nesting Depth", cm.get("max_nesting_depth", 0)])
            writer.writerow(["High-Risk Functions Count", cm.get("high_risk_functions_count", 0)])
            writer.writerow(["Bounded Static Paths Evaluated", cm.get("bounded_static_paths_evaluated", 0)])
            writer.writerow([])

            if hotspots:
                writer.writerow(["SECTION: CYCLOMATIC COMPLEXITY HOTSPOTS"])
                writer.writerow(["Callable Symbol", "File Path", "Cyclomatic Complexity", "Nesting Depth", "Branch Count", "Risk Level"])
                for h in hotspots:
                    writer.writerow([h.get("symbol"), h.get("file"), h.get("cyclomatic_complexity"), h.get("nesting_depth"), h.get("branch_count"), h.get("risk_level")])
                writer.writerow([])

            if unreachable:
                writer.writerow(["SECTION: STATICALLY UNREACHABLE CODE BLOCKS"])
                writer.writerow(["ID", "File Path", "Line", "Enclosing Symbol", "Unreachability Reason", "Status"])
                for u in unreachable:
                    writer.writerow([u.get("id"), u.get("file"), u.get("line"), u.get("enclosing_symbol"), u.get("reason"), u.get("status")])
                writer.writerow([])

        # Phase 06 Specific Tables
        elif report_data.phase_number == 6 and "data_flow_summary" in p_data:
            df_sum = p_data.get("data_flow_summary", {})
            du = p_data.get("def_use_metrics", {})
            ss = p_data.get("source_sink_metrics", {})
            sens = p_data.get("sensitive_flows", [])
            hotspots = p_data.get("data_hotspots", [])

            writer.writerow(["SECTION: DATA FLOW SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Data Nodes", df_sum.get("total_data_nodes", 0)])
            writer.writerow(["Total Data Edges", df_sum.get("total_data_edges", 0)])
            writer.writerow(["Source Files Analyzed", df_sum.get("source_files_analyzed", 0)])
            writer.writerow(["Resolved Flows", df_sum.get("resolved_flows", 0)])
            writer.writerow(["Partially Resolved", df_sum.get("partially_resolved", 0)])
            writer.writerow(["Ambiguous Flows", df_sum.get("ambiguous_flows", 0)])
            writer.writerow(["Unresolved Flows", df_sum.get("unresolved_flows", 0)])
            writer.writerow(["Resolution Rate (%)", df_sum.get("resolution_rate_pct", 0.0)])
            writer.writerow([])

            writer.writerow(["SECTION: DEFINITIONS AND USES"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Variable Definitions", du.get("total_definitions", 0)])
            writer.writerow(["Total Variable Uses", du.get("total_uses", 0)])
            writer.writerow(["Def-Use Chains", du.get("def_use_chains", 0)])
            writer.writerow(["Use-Def Chains", du.get("use_def_chains", 0)])
            writer.writerow(["Reaching Definitions Evaluated", du.get("reaching_definitions_evaluated", 0)])
            writer.writerow(["Live Variables Analyzed", du.get("live_variables_analyzed", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: DATA SOURCES AND SINKS"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Detected Data Sources", ss.get("total_sources", 0)])
            writer.writerow(["Total Detected Data Sinks", ss.get("total_sinks", 0)])
            writer.writerow(["Source-to-Sink Taint Paths", ss.get("source_to_sink_paths", 0)])
            writer.writerow(["HTTP Sources", ss.get("http_sources", 0)])
            writer.writerow(["Database Sources", ss.get("database_sources", 0)])
            writer.writerow(["Database Sinks", ss.get("db_sinks", 0)])
            writer.writerow(["HTTP Sinks", ss.get("http_sinks", 0)])
            writer.writerow(["Log Sinks", ss.get("log_sinks", 0)])
            writer.writerow([])

            if sens:
                writer.writerow(["SECTION: SENSITIVE DATA FLOWS"])
                writer.writerow(["ID", "Category", "Source Location", "Transformations", "Sink Location", "Redaction Status", "Risk Level"])
                for s in sens:
                    writer.writerow([s.get("id"), s.get("category"), f"{s.get('source')} ({s.get('source_file')}:L{s.get('source_line')})", s.get("transformation_chain"), f"{s.get('sink')} ({s.get('sink_file')}:L{s.get('sink_line')})", s.get("redact_status"), s.get("risk_level")])
                writer.writerow([])

            if hotspots:
                writer.writerow(["SECTION: DATA FLOW RISK HOTSPOTS"])
                writer.writerow(["Data Symbol", "File Path", "Definitions", "Uses", "Downstream Sinks", "Fan-Out Degree", "Risk Level", "Reason"])
                for h in hotspots:
                    writer.writerow([h.get("symbol"), h.get("file"), h.get("definitions_count"), h.get("uses_count"), h.get("downstream_sinks"), h.get("fan_out_degree"), h.get("risk_level"), h.get("reason")])
                writer.writerow([])

        # Phase 07 Specific Tables
        elif report_data.phase_number == 7 and "uckg_summary" in p_data:
            uckg = p_data.get("uckg_summary", {})
            e_tax = p_data.get("entity_taxonomy", {})
            r_tax = p_data.get("relationship_taxonomy", {})
            g_qual = p_data.get("graph_quality", {})
            hotspots = p_data.get("hotspots", [])
            conflicts = p_data.get("conflicts", [])

            writer.writerow(["SECTION: UNIFIED SOFTWARE KNOWLEDGE GRAPH SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Canonical Entities", uckg.get("total_canonical_entities", 0)])
            writer.writerow(["Total Unified Relationships", uckg.get("total_unified_relationships", 0)])
            writer.writerow(["Cross-Phase Graph Links", uckg.get("cross_phase_links", 0)])
            writer.writerow(["Graph Provenance Rate (%)", uckg.get("graph_provenance_rate_pct", 0.0)])
            writer.writerow(["Resolution Coverage Rate (%)", uckg.get("resolution_coverage_pct", 0.0)])
            writer.writerow([])

            writer.writerow(["SECTION: GRAPH QUALITY AND HEALTH METRICS"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Integrity Score (%)", g_qual.get("integrity_score_pct", 0.0)])
            writer.writerow(["Completeness Score (%)", g_qual.get("completeness_score_pct", 0.0)])
            writer.writerow(["Detected Conflicts Count", g_qual.get("conflict_count", 0)])
            writer.writerow(["Orphan Entities Count", g_qual.get("orphan_entities_count", 0)])
            writer.writerow(["Duplicate Candidates Count", g_qual.get("duplicate_candidates_count", 0)])
            writer.writerow([])

            writer.writerow(["SECTION: ENTITY TAXONOMY BREAKDOWN"])
            writer.writerow(["Entity Category", "Count"])
            for ek, ev in e_tax.items():
                writer.writerow([ek, ev])
            writer.writerow([])

            writer.writerow(["SECTION: RELATIONSHIP TAXONOMY BREAKDOWN"])
            writer.writerow(["Relationship Type", "Count"])
            for rk, rv in r_tax.items():
                writer.writerow([rk, rv])
            writer.writerow([])

            if hotspots:
                writer.writerow(["SECTION: ARCHITECTURAL CENTRALITY HOTSPOTS"])
                writer.writerow(["Entity Name", "File Path", "Centrality Degree", "In Degree", "Out Degree", "Architectural Reason"])
                for h in hotspots:
                    writer.writerow([h.get("name"), h.get("file"), h.get("degree"), h.get("in_degree"), h.get("out_degree"), h.get("reason")])
                writer.writerow([])

            if conflicts:
                writer.writerow(["SECTION: GRAPH CONFLICTS AUDIT"])
                writer.writerow(["Conflict ID", "Target Entity / Edge", "Phase A", "Phase B", "Description", "Resolution Status"])
                for c in conflicts:
                    writer.writerow([c.get("conflict_id"), c.get("entity_or_rel"), c.get("phase_a"), c.get("phase_b"), c.get("description"), c.get("resolution")])
                writer.writerow([])

        # Phase 08 Specific Tables
        elif report_data.phase_number == 8 and "logic_summary" in p_data:
            ls = p_data.get("logic_summary", {})
            rules = p_data.get("rules", [])
            decisions = p_data.get("decisions", [])
            policies = p_data.get("policies", [])
            transitions = p_data.get("state_transitions", [])
            workflows = p_data.get("workflows", [])
            conflicts = p_data.get("conflicts", [])
            smells = p_data.get("logic_smells", [])

            writer.writerow(["SECTION: LOGIC INTELLIGENCE SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Static Logic Rules", ls.get("total_rules", 0)])
            writer.writerow(["Total Decision Points", ls.get("total_decisions", 0)])
            writer.writerow(["Total Conditions Evaluated", ls.get("total_conditions", 0)])
            writer.writerow(["Total Policies Extracted", ls.get("total_policies", 0)])
            writer.writerow(["Total Validation Gates", ls.get("total_validations", 0)])
            writer.writerow(["Total Calculations", ls.get("total_calculations", 0)])
            writer.writerow(["Total States", ls.get("total_states", 0)])
            writer.writerow(["Total Workflows", ls.get("total_workflows", 0)])
            writer.writerow(["Predicate Resolution Rate (%)", ls.get("resolution_rate_pct", 0.0)])
            writer.writerow([])

            if rules:
                writer.writerow(["SECTION: LOGIC RULES"])
                writer.writerow(["Rule ID", "Rule Name", "Type", "Condition Predicate", "Outcome", "Source File", "Source Line", "Confidence"])
                for r in rules:
                    writer.writerow([r.get("id"), r.get("name"), r.get("rule_type"), r.get("condition"), r.get("outcome"), r.get("source_file"), r.get("source_line"), r.get("confidence")])
                writer.writerow([])

            if decisions:
                writer.writerow(["SECTION: DECISIONS AND DECISION TABLES"])
                writer.writerow(["Decision ID", "Location", "Decision Type", "Conditions Count", "Outcomes", "Complexity", "Confidence"])
                for d_item in decisions:
                    writer.writerow([d_item.get("id"), d_item.get("location"), d_item.get("decision_type"), d_item.get("conditions_count"), ", ".join(d_item.get("outcomes", [])), d_item.get("complexity"), d_item.get("confidence")])
                writer.writerow([])

            if policies:
                writer.writerow(["SECTION: AUTHORIZATION POLICIES"])
                writer.writerow(["Policy ID", "Subject", "Action", "Resource", "Condition", "Effect", "Confidence"])
                for pol in policies:
                    writer.writerow([pol.get("policy_id"), pol.get("subject"), pol.get("action"), pol.get("resource"), pol.get("condition"), pol.get("effect"), pol.get("confidence")])
                writer.writerow([])

            if transitions:
                writer.writerow(["SECTION: STATE TRANSITIONS"])
                writer.writerow(["From State", "Trigger Event", "Condition", "To State", "Location", "Confidence"])
                for st in transitions:
                    writer.writerow([st.get("from_state"), st.get("trigger"), st.get("condition"), st.get("to_state"), st.get("location"), st.get("confidence")])
                writer.writerow([])

            if conflicts:
                writer.writerow(["SECTION: LOGIC CONFLICTS AUDIT"])
                writer.writerow(["Conflict ID", "Rule A", "Rule B", "Difference", "Scope", "Evidence Location", "Severity", "Confidence"])
                for c in conflicts:
                    writer.writerow([c.get("conflict_id"), c.get("rule_a"), c.get("rule_b"), c.get("difference"), c.get("scope"), c.get("evidence"), c.get("severity"), c.get("confidence")])
                writer.writerow([])

        # Phase 09 Specific Tables
        elif report_data.phase_number == 9 and "reasoning_summary" in p_data:
            rs = p_data.get("reasoning_summary", {})
            rm = p_data.get("retrieval_metrics", {})
            claims = p_data.get("claim_validation_audit", [])
            traces = p_data.get("sample_reasoning_traces", [])

            writer.writerow(["SECTION: AI SOFTWARE REASONING SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Queries Evaluated", rs.get("total_queries_evaluated", 0)])
            writer.writerow(["Intents Classified", rs.get("intents_classified", 0)])
            writer.writerow(["Entities Resolved", rs.get("entities_resolved", 0)])
            writer.writerow(["Evidence Bundles Built", rs.get("evidence_bundles_built", 0)])
            writer.writerow(["Raw Claims Extracted", rs.get("raw_claims_extracted", 0)])
            writer.writerow(["Validated Claims", rs.get("validated_claims", 0)])
            writer.writerow(["Rejected Claims", rs.get("rejected_claims", 0)])
            writer.writerow(["Citation Binding Rate (%)", rs.get("citation_binding_rate_pct", 0.0)])
            writer.writerow(["Avg Query Latency (ms)", rs.get("avg_latency_ms", 0.0)])
            writer.writerow([])

            writer.writerow(["SECTION: GRAPH-RAG RETRIEVAL METRICS"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Symbols Retrieved", rm.get("symbols_retrieved", 0)])
            writer.writerow(["UCKG Nodes Retrieved", rm.get("graph_nodes_retrieved", 0)])
            writer.writerow(["UCKG Edges Retrieved", rm.get("graph_edges_retrieved", 0)])
            writer.writerow(["Source Snippets Retrieved", rm.get("source_snippets_retrieved", 0)])
            writer.writerow(["Logic Findings Retrieved", rm.get("logic_findings_retrieved", 0)])
            writer.writerow(["Hybrid Ranking Precision (%)", rm.get("hybrid_ranking_precision_pct", 0.0)])
            writer.writerow(["Hybrid Ranking Recall (%)", rm.get("hybrid_ranking_recall_pct", 0.0)])
            writer.writerow([])

            if claims:
                writer.writerow(["SECTION: CLAIM VALIDATION AUDIT"])
                writer.writerow(["Claim ID", "Statement", "Claim Type", "Certainty", "Validation Status", "Evidence Reason"])
                for cl in claims:
                    writer.writerow([cl.get("claim_id"), cl.get("statement"), cl.get("claim_type"), cl.get("certainty"), cl.get("validation_status"), cl.get("reason")])
                writer.writerow([])

        # Phase 10 Specific Tables
        elif report_data.phase_number == 10 and "qa_summary" in p_data:
            qs = p_data.get("qa_summary", {})
            risks = p_data.get("qa_risks", [])
            gaps = p_data.get("qa_gaps", [])
            reqs = p_data.get("qa_requirements", [])

            writer.writerow(["SECTION: QA INTELLIGENCE SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Testable Code Entities", qs.get("total_testable_entities", 0)])
            writer.writerow(["Total Requirements Mapped", qs.get("total_requirements", 0)])
            writer.writerow(["Total Discovered Test Cases", qs.get("total_tests", 0)])
            writer.writerow(["Total Test Coverage Gaps", qs.get("total_gaps", 0)])
            writer.writerow(["Critical Gaps Count", qs.get("critical_gaps_count", 0)])
            writer.writerow(["High Risks Count", qs.get("high_risks_count", 0)])
            writer.writerow(["Static Coverage Rate (%)", qs.get("static_coverage_pct", 0.0)])
            writer.writerow([])

            if risks:
                writer.writerow(["SECTION: QA RISK EVALUATION"])
                writer.writerow(["Entity Name", "Entity Type", "Risk Score", "Risk Level", "Explanation"])
                for r in risks:
                    writer.writerow([r.get("entity_name"), r.get("entity_type"), r.get("risk_score"), r.get("risk_level"), r.get("explanation")])
                writer.writerow([])

            if gaps:
                writer.writerow(["SECTION: TEST GAP AUDIT"])
                writer.writerow(["Gap ID", "Title", "Gap Type", "Severity", "Description", "Recommended Scenario"])
                for g in gaps:
                    writer.writerow([g.get("id"), g.get("title"), g.get("gap_type"), g.get("severity"), g.get("description"), g.get("recommended_scenario")])
                writer.writerow([])

            if reqs:
                writer.writerow(["SECTION: QA REQUIREMENTS"])
                writer.writerow(["Requirement ID", "Title", "Requirement Type", "Priority", "Category", "Status"])
                for rq in reqs:
                    writer.writerow([rq.get("id"), rq.get("title"), rq.get("requirement_type"), rq.get("priority"), rq.get("category"), rq.get("status")])
                writer.writerow([])

        # Phase 11 Specific Tables
        elif report_data.phase_number == 11 and "test_generation_summary" in p_data:
            tgs = p_data.get("test_generation_summary", {})
            designs = p_data.get("test_designs", [])
            arts = p_data.get("generated_artifacts", [])
            datasets = p_data.get("synthetic_datasets", [])

            writer.writerow(["SECTION: TEST GENERATION SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Test Designs", tgs.get("total_test_designs", 0)])
            writer.writerow(["Scenarios Synthesized", tgs.get("total_scenarios_generated", 0)])
            writer.writerow(["Generated Code Artifacts", tgs.get("total_artifacts_generated", 0)])
            writer.writerow(["Syntax Validation Pass Rate (%)", tgs.get("syntax_validation_pass_rate_pct", 0.0)])
            writer.writerow(["Framework Compliance (%)", tgs.get("framework_compliance_pct", 0.0)])
            writer.writerow(["Traceability Rate (%)", tgs.get("traceability_rate_pct", 0.0)])
            writer.writerow(["Security Scan Pass Rate (%)", tgs.get("security_scan_pass_rate_pct", 0.0)])
            writer.writerow(["Approved Artifacts Count", tgs.get("approved_artifacts_count", 0)])
            writer.writerow(["Pending Review Count", tgs.get("pending_review_count", 0)])
            writer.writerow([])

            if designs:
                writer.writerow(["SECTION: TEST DESIGN STRATEGIES"])
                writer.writerow(["Design ID", "Target Symbol", "Test Type", "Framework", "Scenarios", "Strategy"])
                for ds in designs:
                    writer.writerow([ds.get("id"), ds.get("target_symbol"), ds.get("test_type"), ds.get("framework"), ds.get("scenarios_count"), ds.get("strategy")])
                writer.writerow([])

            if arts:
                writer.writerow(["SECTION: GENERATED TEST ARTIFACTS"])
                writer.writerow(["Artifact ID", "Target Symbol", "Type", "Language", "Framework", "File Path", "Review Status", "Syntax Valid", "Security Clean"])
                for a in arts:
                    writer.writerow([a.get("id"), a.get("target_symbol"), a.get("type"), a.get("language"), a.get("framework"), a.get("file_path"), a.get("status"), "Yes" if a.get("syntax_valid") else "No", "Yes" if a.get("security_clean") else "No"])
                writer.writerow([])

            if datasets:
                writer.writerow(["SECTION: SYNTHETIC TEST DATASETS"])
                writer.writerow(["Dataset ID", "Dataset Name", "Boundary Type", "Validity", "Deterministic", "Sample Values"])
                for dset in datasets:
                    writer.writerow([dset.get("dataset_id"), dset.get("name"), dset.get("boundary_type"), dset.get("validity"), "Yes" if dset.get("deterministic") else "No", dset.get("sample_values")])
                writer.writerow([])

        # Phase 12 Specific Tables
        elif report_data.phase_number == 12 and "execution_summary" in p_data:
            es = p_data.get("execution_summary", {})
            safety = p_data.get("safety_audit", [])
            failures = p_data.get("runtime_failures", [])
            flaky = p_data.get("flaky_assessments", [])
            cov = p_data.get("coverage_summary", [])

            writer.writerow(["SECTION: RUNTIME EXECUTION SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Executed Tests", es.get("total_tests_executed", 0)])
            writer.writerow(["Passed Tests Count", es.get("passed_tests_count", 0)])
            writer.writerow(["Failed Tests Count", es.get("failed_tests_count", 0)])
            writer.writerow(["Skipped Tests Count", es.get("skipped_tests_count", 0)])
            writer.writerow(["Pass Rate (%)", es.get("pass_rate_pct", 0.0)])
            writer.writerow(["Flaky Candidates Count", es.get("flaky_candidates_count", 0)])
            writer.writerow(["Runtime Line Coverage (%)", es.get("runtime_coverage_line_pct", 0.0)])
            writer.writerow(["Runtime Branch Coverage (%)", es.get("runtime_coverage_branch_pct", 0.0)])
            writer.writerow(["Production Targets Blocked Count", es.get("production_targets_blocked_count", 0)])
            writer.writerow(["Total Execution Duration (ms)", es.get("total_duration_ms", 0)])
            writer.writerow([])

            if safety:
                writer.writerow(["SECTION: EXECUTION SAFETY AUDIT"])
                writer.writerow(["Rule ID", "Target Type", "Description", "Evaluations", "Status", "Verdict"])
                for s in safety:
                    writer.writerow([s.get("rule_id"), s.get("target_type"), s.get("rule_description"), s.get("evaluations_count"), s.get("status"), s.get("verdict")])
                writer.writerow([])

            if failures:
                writer.writerow(["SECTION: RUNTIME FAILURES"])
                writer.writerow(["Test ID", "Test Name", "Category", "Target Symbol", "File Path", "Error Message", "Attempt", "Duration (ms)"])
                for f in failures:
                    writer.writerow([f.get("test_id"), f.get("test_name"), f.get("category"), f.get("target_symbol"), f.get("file_path"), f.get("error_message"), f.get("attempt"), f.get("duration_ms")])
                writer.writerow([])

            if flaky:
                writer.writerow(["SECTION: FLAKY TEST ASSESSMENTS"])
                writer.writerow(["Test ID", "Test Name", "Attempt Sequence", "Flaky Status", "Confidence", "Reason"])
                for fl in flaky:
                    writer.writerow([fl.get("test_id"), fl.get("test_name"), fl.get("attempt_sequence"), fl.get("flaky_status"), fl.get("confidence"), fl.get("reason")])
                writer.writerow([])

            if cov:
                writer.writerow(["SECTION: RUNTIME COVERAGE"])
                writer.writerow(["Module", "Lines Covered", "Lines Total", "Line Coverage %", "Branches Covered", "Branches Total", "Branch Coverage %"])
                for c in cov:
                    writer.writerow([c.get("module"), c.get("lines_covered"), c.get("lines_total"), c.get("line_coverage_pct"), c.get("branches_covered"), c.get("branches_total"), c.get("branch_coverage_pct")])
                writer.writerow([])

        # Phase 13 Specific Tables
        elif report_data.phase_number == 13 and "defect_summary" in p_data:
            ds = p_data.get("defect_summary", {})
            rc = p_data.get("root_causes", [])
            clusters = p_data.get("failure_clusters", [])
            regressions = p_data.get("regressions", [])
            repairs = p_data.get("repair_candidates", [])

            writer.writerow(["SECTION: DEFECT INTELLIGENCE SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Failures Ingested", ds.get("total_failures_ingested", 0)])
            writer.writerow(["Failure Clusters Count", ds.get("failure_clusters_count", 0)])
            writer.writerow(["Total Defects Triaged", ds.get("total_defects_triaged", 0)])
            writer.writerow(["Confirmed Defects Count", ds.get("confirmed_defects_count", 0)])
            writer.writerow(["Suspected Defects Count", ds.get("suspected_defects_count", 0)])
            writer.writerow(["Critical Severity Count", ds.get("critical_severity_count", 0)])
            writer.writerow(["Reproducibility Rate (%)", ds.get("reproducibility_rate_pct", 0.0)])
            writer.writerow(["Graph-Grounded Root Causes", ds.get("graph_grounded_root_causes_count", 0)])
            writer.writerow(["Repair Candidates Generated", ds.get("repair_candidates_generated_count", 0)])
            writer.writerow([])

            if rc:
                writer.writerow(["SECTION: ROOT CAUSE CANDIDATES"])
                writer.writerow(["Candidate ID", "Defect ID", "Target Symbol", "File Path", "Line Number", "Hypothesis", "Severity", "Priority", "Confidence"])
                for r in rc:
                    writer.writerow([r.get("candidate_id"), r.get("defect_id"), r.get("target_symbol"), r.get("file_path"), r.get("line_number"), r.get("hypothesis"), r.get("severity"), r.get("priority"), r.get("confidence")])
                writer.writerow([])

            if clusters:
                writer.writerow(["SECTION: FAILURE CLUSTERS"])
                writer.writerow(["Cluster ID", "Cluster Name", "Failures Count", "Primary Symbol", "Common Call Path", "Suspected Root Cause"])
                for cl in clusters:
                    writer.writerow([cl.get("cluster_id"), cl.get("name"), cl.get("failures_count"), cl.get("primary_symbol"), cl.get("common_call_path"), cl.get("suspected_root_cause")])
                writer.writerow([])

            if regressions:
                writer.writerow(["SECTION: REGRESSION OBSERVATIONS"])
                writer.writerow(["Defect ID", "Target Symbol", "First Passing Revision", "First Failing Revision", "Regression Origin", "Status"])
                for rg in regressions:
                    writer.writerow([rg.get("defect_id"), rg.get("target_symbol"), rg.get("first_passing_revision"), rg.get("first_failing_revision"), rg.get("regression_origin"), rg.get("status")])
                writer.writerow([])

            if repairs:
                writer.writerow(["SECTION: REPAIR CANDIDATES"])
                writer.writerow(["Candidate ID", "Defect ID", "Suspected File", "Suspected Symbol", "Problem Summary", "Expected Behavior", "Confidence"])
                for rp in repairs:
                    writer.writerow([rp.get("candidate_id"), rp.get("defect_id"), rp.get("suspected_file"), rp.get("suspected_symbol"), rp.get("problem_summary"), rp.get("expected_behavior"), rp.get("confidence")])
                writer.writerow([])

        # Phase 14 Specific Tables
        elif report_data.phase_number == 14 and "repair_summary" in p_data:
            rs = p_data.get("repair_summary", {})
            strategies = p_data.get("repair_strategies", [])
            validations = p_data.get("patch_validations", [])
            risks = p_data.get("patch_risks", [])
            reviews = p_data.get("review_audits", [])

            writer.writerow(["SECTION: INTELLIGENT REPAIR SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Repair Requests", rs.get("total_repair_requests", 0)])
            writer.writerow(["Repair Candidates Generated", rs.get("repair_candidates_generated", 0)])
            writer.writerow(["Patches Validated Count", rs.get("patches_validated_count", 0)])
            writer.writerow(["Patches Approved Count", rs.get("patches_approved_count", 0)])
            writer.writerow(["Patches Applied Count", rs.get("patches_applied_count", 0)])
            writer.writerow(["Rollbacks Available Count", rs.get("rollbacks_available_count", 0)])
            writer.writerow(["Verification Rate (%)", rs.get("verification_rate_pct", 0.0)])
            writer.writerow(["Average Patch Size (lines)", rs.get("average_patch_size_lines", 0.0)])
            writer.writerow(["Average Quality Score", rs.get("average_quality_score", 0.0)])
            writer.writerow(["Zero Safety Violations", "Yes" if rs.get("zero_safety_violations") else "No"])
            writer.writerow([])

            if strategies:
                writer.writerow(["SECTION: REPAIR STRATEGIES"])
                writer.writerow(["Candidate ID", "Defect ID", "Strategy Name", "Target Symbol", "File Path", "Rationale", "Confidence"])
                for s in strategies:
                    writer.writerow([s.get("candidate_id"), s.get("defect_id"), s.get("strategy_name"), s.get("target_symbol"), s.get("file_path"), s.get("rationale"), s.get("confidence")])
                writer.writerow([])

            if validations:
                writer.writerow(["SECTION: PATCH VALIDATION AUDIT"])
                writer.writerow(["Candidate ID", "Syntax Valid", "Symbol Valid", "Build Valid", "Targeted Tests Passed", "Regression Tests Passed", "Security Passed", "Verification Level"])
                for v in validations:
                    writer.writerow([v.get("candidate_id"), "PASS" if v.get("syntax_valid") else "FAIL", "PASS" if v.get("symbol_valid") else "FAIL", "PASS" if v.get("build_valid") else "FAIL", "PASS" if v.get("targeted_tests_passed") else "FAIL", "PASS" if v.get("regression_tests_passed") else "FAIL", "PASS" if v.get("security_passed") else "FAIL", v.get("verification_level")])
                writer.writerow([])

            if risks:
                writer.writerow(["SECTION: PATCH RISK AND QUALITY"])
                writer.writerow(["Candidate ID", "Lines Changed", "Risk Score", "Risk Level", "Quality Score", "Blast Radius"])
                for r in risks:
                    writer.writerow([r.get("candidate_id"), r.get("lines_changed"), r.get("risk_score"), r.get("risk_level"), r.get("quality_score"), r.get("blast_radius")])
                writer.writerow([])

            if reviews:
                writer.writerow(["SECTION: REVIEW AND ROLLBACK AUDIT"])
                writer.writerow(["Repair ID", "Candidate ID", "Action", "Reviewed By", "Comments", "Rollback Status"])
                for rv in reviews:
                    writer.writerow([rv.get("repair_id"), rv.get("candidate_id"), rv.get("action"), rv.get("reviewed_by"), rv.get("comments"), rv.get("rollback_status")])
                writer.writerow([])

        # Phase 15 Specific Tables
        elif report_data.phase_number == 15 and "quality_summary" in p_data:
            qs = p_data.get("quality_summary", {})
            scorecard = p_data.get("quality_scorecard", [])
            gates = p_data.get("gate_evaluations", [])
            hotspots = p_data.get("quality_hotspots", [])
            recs = p_data.get("quality_recommendations", [])

            writer.writerow(["SECTION: CONTINUOUS QUALITY SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Change Events Ingested", qs.get("total_change_events_ingested", 0)])
            writer.writerow(["Quality Pipelines Executed", qs.get("quality_pipelines_executed", 0)])
            writer.writerow(["Quality Snapshots Recorded", qs.get("quality_snapshots_recorded", 0)])
            writer.writerow(["Quality Dimensions Evaluated", qs.get("quality_dimensions_evaluated", 0)])
            writer.writerow(["Overall Quality Score", qs.get("overall_quality_score", 0.0)])
            writer.writerow(["Overall Gate Decision", qs.get("overall_gate_decision", "UNKNOWN")])
            writer.writerow(["Active Quality Gates Count", qs.get("active_quality_gates_count", 0)])
            writer.writerow(["Gates Passed Count", qs.get("gates_passed_count", 0)])
            writer.writerow(["Gates Warn Count", qs.get("gates_warn_count", 0)])
            writer.writerow(["Gates Blocked Count", qs.get("gates_blocked_count", 0)])
            writer.writerow(["Quality Hotspots Count", qs.get("quality_hotspots_count", 0)])
            writer.writerow(["Actionable Recommendations Count", qs.get("actionable_recommendations_count", 0)])
            writer.writerow([])

            if scorecard:
                writer.writerow(["SECTION: QUALITY SCORECARD AND TRENDS"])
                writer.writerow(["Dimension", "Score", "Trend", "Confidence", "Status", "Key Metric"])
                for sc in scorecard:
                    writer.writerow([sc.get("dimension"), sc.get("score"), sc.get("trend"), sc.get("confidence"), sc.get("status"), sc.get("key_metric")])
                writer.writerow([])

            if gates:
                writer.writerow(["SECTION: QUALITY GATE EVALUATIONS"])
                writer.writerow(["Rule Name", "Rule Type", "Threshold", "Actual", "Decision", "Explanation"])
                for g in gates:
                    writer.writerow([g.get("rule_name"), g.get("rule_type"), g.get("threshold_value"), g.get("actual_value"), g.get("decision"), g.get("explanation")])
                writer.writerow([])

            if hotspots:
                writer.writerow(["SECTION: QUALITY REGRESSIONS AND HOTSPOTS"])
                writer.writerow(["Hotspot ID", "Component Name", "Risk Score", "Complexity", "Change Frequency", "Test Coverage", "Recommendation"])
                for hs in hotspots:
                    writer.writerow([hs.get("hotspot_id"), hs.get("component_name"), hs.get("risk_score"), hs.get("complexity"), hs.get("change_frequency"), hs.get("test_coverage"), hs.get("recommendation")])
                writer.writerow([])

            if recs:
                writer.writerow(["SECTION: QUALITY RECOMMENDATIONS"])
                writer.writerow(["Recommendation ID", "Priority", "Target Component", "Category", "Rationale", "Expected Benefit", "Status"])
                for rc in recs:
                    writer.writerow([rc.get("recommendation_id"), rc.get("priority"), rc.get("target_component"), rc.get("category"), rc.get("rationale"), rc.get("expected_benefit"), rc.get("status")])
                writer.writerow([])

        # Phase 16 Specific Tables
        elif report_data.phase_number == 16 and "release_summary" in p_data:
            rel = p_data.get("release_summary", {})
            scope = p_data.get("release_scope", {})
            factors = p_data.get("release_risk_factors", [])
            gates = p_data.get("quality_gates", [])
            apps = p_data.get("approvals", [])
            wvs = p_data.get("waivers", [])

            writer.writerow(["SECTION: RELEASE INTELLIGENCE SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Release ID", rel.get("release_id")])
            writer.writerow(["Version", rel.get("version")])
            writer.writerow(["Release Name", rel.get("release_name")])
            writer.writerow(["Release Type", rel.get("release_type")])
            writer.writerow(["Environment", rel.get("environment")])
            writer.writerow(["Baseline Revision", rel.get("baseline_revision")])
            writer.writerow(["Overall Decision", rel.get("overall_release_decision")])
            writer.writerow(["Readiness Status", rel.get("release_readiness_status")])
            writer.writerow(["Release Risk Score", rel.get("release_risk_score")])
            writer.writerow(["Release Risk Level", rel.get("release_risk_level")])
            writer.writerow(["Passed Gates Count", rel.get("passed_gates_count")])
            writer.writerow(["Warning Gates Count", rel.get("warning_gates_count")])
            writer.writerow(["Blocking Gates Count", rel.get("blocking_gates_count")])
            writer.writerow(["Required Approvals Received", rel.get("required_approvals_received")])
            writer.writerow([])

            writer.writerow(["SECTION: RELEASE SCOPE AND IMPACT"])
            writer.writerow(["Scope Metric", "Value"])
            writer.writerow(["Changed Files", scope.get("changed_files_count")])
            writer.writerow(["Changed Symbols", scope.get("changed_symbols_count")])
            writer.writerow(["Directly Affected Entities", scope.get("directly_affected_entities")])
            writer.writerow(["Indirectly Affected Entities", scope.get("indirectly_affected_entities")])
            writer.writerow(["Blast Radius", scope.get("blast_radius")])
            writer.writerow([])

            if factors:
                writer.writerow(["SECTION: RELEASE RISK FACTORS"])
                writer.writerow(["Factor", "Score", "Weight", "Contribution", "Status", "Evidence"])
                for rf in factors:
                    writer.writerow([rf.get("factor"), rf.get("score"), rf.get("weight"), rf.get("contribution"), rf.get("status"), rf.get("evidence")])
                writer.writerow([])

            if gates:
                writer.writerow(["SECTION: RELEASE QUALITY GATES"])
                writer.writerow(["Gate ID", "Gate Name", "Policy", "Threshold", "Observed", "Status", "Evidence"])
                for g in gates:
                    writer.writerow([g.get("gate_id"), g.get("gate_name"), g.get("policy"), g.get("threshold"), g.get("observed"), g.get("status"), g.get("evidence")])
                writer.writerow([])

            if apps:
                writer.writerow(["SECTION: RELEASE APPROVALS"])
                writer.writerow(["Role", "Approver", "Status", "Timestamp", "Notes"])
                for a in apps:
                    writer.writerow([a.get("role"), a.get("approver"), a.get("status"), a.get("timestamp"), a.get("notes")])
                writer.writerow([])

            if wvs:
                writer.writerow(["SECTION: ACTIVE RELEASE WAIVERS"])
                writer.writerow(["Waiver ID", "Target Gate", "Waived By", "Reason", "Residual Risk", "Expiration"])
                for w in wvs:
                    writer.writerow([w.get("waiver_id"), w.get("target_gate"), w.get("waived_by"), w.get("reason"), w.get("residual_risk"), w.get("expiration")])
                writer.writerow([])

        # Phase 17 Specific Tables
        elif report_data.phase_number == 17 and "runtime_summary" in p_data:
            run = p_data.get("runtime_summary", {})
            card = p_data.get("health_scorecard", [])
            clusters = p_data.get("error_clusters", [])
            incidents = p_data.get("incidents", [])
            verifications = p_data.get("post_release_verification", [])

            writer.writerow(["SECTION: PRODUCTION RUNTIME SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Deployment ID", run.get("deployment_id")])
            writer.writerow(["Release ID", run.get("release_id")])
            writer.writerow(["Environment Name", run.get("environment_name")])
            writer.writerow(["Environment Type", run.get("environment_type")])
            writer.writerow(["Release Version", run.get("release_version")])
            writer.writerow(["Deployment Strategy", run.get("deployment_strategy")])
            writer.writerow(["Verification Status", run.get("verification_status")])
            writer.writerow(["Production Health Status", run.get("production_health_status")])
            writer.writerow(["Overall Health Score", run.get("overall_health_score")])
            writer.writerow(["Runtime Risk Score", run.get("runtime_risk_score")])
            writer.writerow(["Runtime Risk Level", run.get("runtime_risk_level")])
            writer.writerow(["Telemetry Events Ingested", run.get("telemetry_events_ingested")])
            writer.writerow(["Active Error Clusters", run.get("active_error_clusters_count")])
            writer.writerow(["Total Incidents Recorded", run.get("total_incidents_recorded")])
            writer.writerow([])

            if card:
                writer.writerow(["SECTION: PRODUCTION HEALTH SCORECARD"])
                writer.writerow(["Dimension", "Score", "Status", "Confidence", "Key Metric"])
                for sc in card:
                    writer.writerow([sc.get("dimension"), sc.get("score"), sc.get("status"), sc.get("confidence"), sc.get("key_metric")])
                writer.writerow([])

            if clusters:
                writer.writerow(["SECTION: RUNTIME ERROR CLUSTERS"])
                writer.writerow(["Cluster ID", "Exception Type", "Occurrences", "Service", "Mapped Symbol", "Mapped File", "Mapped Line", "Severity"])
                for e in clusters:
                    writer.writerow([e.get("cluster_id"), e.get("exception_type"), e.get("occurrences"), e.get("affected_service"), e.get("mapped_symbol"), e.get("mapped_file"), e.get("mapped_line"), e.get("severity")])
                writer.writerow([])

            if incidents:
                writer.writerow(["SECTION: RUNTIME INCIDENTS"])
                writer.writerow(["Incident ID", "Severity", "Title", "Affected Component", "Detected At", "Duration (min)", "Correlation Reason", "Status"])
                for inc in incidents:
                    writer.writerow([inc.get("incident_id"), inc.get("severity"), inc.get("title"), inc.get("affected_component"), inc.get("detected_at"), inc.get("duration_minutes"), inc.get("correlation_reason"), inc.get("status")])
                writer.writerow([])

            if verifications:
                writer.writerow(["SECTION: POST RELEASE VERIFICATION"])
                writer.writerow(["Verification Item", "Target Condition", "Observed Value", "Status", "Notes"])
                for v in verifications:
                    writer.writerow([v.get("verification_item"), v.get("target_condition"), v.get("observed_value"), v.get("status"), v.get("notes")])
                writer.writerow([])

        # Phase 18 Specific Tables
        elif report_data.phase_number == 18 and "predictive_summary" in p_data:
            pred = p_data.get("predictive_summary", {})
            defects = p_data.get("defect_predictions", [])
            regressions = p_data.get("regression_predictions", [])
            hotspots = p_data.get("predictive_hotspots", [])
            priorities = p_data.get("predictive_test_priorities", [])
            models = p_data.get("model_health", [])

            writer.writerow(["SECTION: PREDICTIVE QUALITY SUMMARY"])
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Predictive Run ID", pred.get("predictive_run_id")])
            writer.writerow(["Project ID", pred.get("project_id")])
            writer.writerow(["Overall Predictive Risk Score", pred.get("overall_predictive_risk_score")])
            writer.writerow(["Overall Predictive Risk Level", pred.get("overall_predictive_risk_level")])
            writer.writerow(["Model Confidence", pred.get("model_confidence")])
            writer.writerow(["Active Model ID", pred.get("active_model_id")])
            writer.writerow(["Active Model Version", pred.get("active_model_version")])
            writer.writerow(["Dataset Version", pred.get("dataset_version")])
            writer.writerow(["Defect Density Forecast", pred.get("defect_density_forecast")])
            writer.writerow(["Predicted Regression Probability", pred.get("predicted_regression_probability")])
            writer.writerow(["Predicted Release Risk Score", pred.get("predicted_release_risk_score")])
            writer.writerow(["Predicted Incident Probability", pred.get("predicted_incident_probability")])
            writer.writerow(["Feature Drift Status", pred.get("feature_drift_status")])
            writer.writerow([])

            if hotspots:
                writer.writerow(["SECTION: PREDICTIVE HOTSPOTS"])
                writer.writerow(["Hotspot ID", "Entity Name", "Predicted Risk Score", "Risk Level", "Impact Score", "Blast Radius", "Primary Signals", "Recommended Action"])
                for h in hotspots:
                    writer.writerow([h.get("hotspot_id"), h.get("entity_name"), h.get("predicted_risk_score"), h.get("risk_level"), h.get("impact_score"), h.get("blast_radius"), h.get("primary_signals"), h.get("recommended_action")])
                writer.writerow([])

            if defects:
                writer.writerow(["SECTION: DEFECT PREDICTIONS"])
                writer.writerow(["Entity Name", "Entity ID", "Defect Probability", "Risk Level", "Complexity", "Code Churn", "Recommended Action"])
                for d_item in defects:
                    writer.writerow([d_item.get("entity_name"), d_item.get("entity_id"), d_item.get("predicted_defect_probability"), d_item.get("risk_level"), d_item.get("cyclomatic_complexity"), d_item.get("code_churn"), d_item.get("recommended_action")])
                writer.writerow([])

            if priorities:
                writer.writerow(["SECTION: PREDICTIVE TEST PRIORITIZATION"])
                writer.writerow(["Rank", "Test Name", "Test Suite", "Action Priority", "Value Score", "Execution Time (sec)", "Rationale"])
                for p_item in priorities:
                    writer.writerow([p_item.get("priority_rank"), p_item.get("test_name"), p_item.get("test_suite"), p_item.get("action_priority"), p_item.get("value_score"), p_item.get("execution_time_sec"), p_item.get("rationale")])
                writer.writerow([])

            if models:
                writer.writerow(["SECTION: MODEL GOVERNANCE"])
                writer.writerow(["Model ID", "Model Type", "Version", "Precision", "Recall", "F1 Score", "ROC AUC", "Drift Status", "Status"])
                for m in models:
                    writer.writerow([m.get("model_id"), m.get("model_type"), m.get("version"), m.get("precision"), m.get("recall"), m.get("f1_score"), m.get("roc_auc"), m.get("feature_drift_status"), m.get("status")])
                writer.writerow([])

        writer.writerow(["SECTION: CAPABILITIES"])
        writer.writerow(["Capability ID", "Capability Name", "Status", "Required", "Evidence Count", "Test Count"])
        for c in report_data.capabilities:
            c_status = c.status.value if hasattr(c.status, "value") else str(c.status)
            writer.writerow([c.capability_id, c.name, c_status, "Yes" if c.required else "No", c.evidence_count, c.test_count])
        writer.writerow([])

        writer.writerow(["SECTION: REST APIS"])
        writer.writerow(["Method", "Path", "Purpose", "Status"])
        for api in report_data.api_endpoints:
            api_status = api.status.value if hasattr(api.status, "value") else str(api.status)
            writer.writerow([api.method, api.path, api.purpose, api_status])
        writer.writerow([])

        writer.writerow(["SECTION: ARTIFACTS"])
        writer.writerow(["Artifact Name", "Type", "Location", "Checksum SHA256"])
        for art in report_data.artifacts:
            writer.writerow([art.name, art.type, art.location, art.checksum_sha256])

        if report_data.warnings:
            writer.writerow([])
            writer.writerow(["SECTION: WARNINGS"])
            for w in report_data.warnings:
                writer.writerow([w])

        if report_data.known_limitations:
            writer.writerow([])
            writer.writerow(["SECTION: LIMITATIONS"])
            for lim in report_data.known_limitations:
                writer.writerow([lim])

        return output.getvalue()
