"""
HTML Report Generator for IBM BOB Phase Reporting Engine.
"""

from __future__ import annotations

import html

from app.reports.engine.definitions import UniversalPhaseReportData


class HtmlReportGenerator:
    """Generates self-contained, responsive HTML executive phase reports."""

    @classmethod
    def generate_html(cls, report_data: UniversalPhaseReportData) -> str:
        d = report_data
        overall_pct = d.completion.overall
        status_color = "#10B981" if d.status == "COMPLETED" else "#F59E0B"

        # Capabilities Table
        caps_rows = ""
        for c in d.capabilities:
            status_str = c.status.value if hasattr(c.status, "value") else str(c.status)
            caps_rows += f"""
            <tr>
                <td style="padding: 10px; border-bottom: 1px solid #1F2937; font-weight: 600;">{html.escape(c.name)}</td>
                <td style="padding: 10px; border-bottom: 1px solid #1F2937;"><span style="background: #064E3B; color: #34D399; padding: 3px 8px; border-radius: 4px; font-size: 12px; font-weight: bold;">{status_str}</span></td>
                <td style="padding: 10px; border-bottom: 1px solid #1F2937;">{'Yes' if c.required else 'No'}</td>
                <td style="padding: 10px; border-bottom: 1px solid #1F2937;">{c.evidence_count} evidence files</td>
                <td style="padding: 10px; border-bottom: 1px solid #1F2937;">{c.test_count} tests</td>
            </tr>
            """

        done_list = "".join([f"<li>{html.escape(item)}</li>" for item in d.what_has_been_done])
        remaining_list = "".join([f"<li>{html.escape(item)}</li>" for item in d.remaining_work])
        limitations_list = "".join([f"<li>{html.escape(item)}</li>" for item in d.known_limitations])
        warnings_list = "".join([f"<li style='color: #FBBF24;'>{html.escape(item)}</li>" for item in d.warnings])

        api_rows = ""
        for api in d.api_endpoints:
            api_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #38BDF8;">{api.method}</td>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;">{html.escape(api.path)}</td>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937;">{html.escape(api.purpose)}</td>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937;">{api.status}</td>
            </tr>
            """

        artifact_rows = ""
        for art in d.artifacts:
            chk = art.checksum_sha256[:16] + "..." if len(art.checksum_sha256) > 16 else art.checksum_sha256
            artifact_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937; font-weight: 600;">{html.escape(art.name)}</td>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937;">{art.type}</td>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;">{chk}</td>
                <td style="padding: 8px; border-bottom: 1px solid #1F2937;">{art.size_bytes:,} B</td>
            </tr>
            """

        # Phase-Specific Custom HTML Content
        phase_custom_html = ""
        p_data = d.phase_specific_data or {}

        if d.phase_number == 1 and "statistics" in p_data:
            stats = p_data.get("statistics", {})
            langs = p_data.get("languages", [])
            fwks = p_data.get("frameworks", [])
            secrets = p_data.get("secret_findings", [])

            lang_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(l['language'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{l['file_count']:,}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{l['line_count']:,}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{l['percentage']}%</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{'Available' if l.get('parser_supported') else 'N/A'}</td></tr>"
                for l in langs
            ])

            fwk_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(fw['name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(fw['language'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #A7F3D0;'>{html.escape(fw['version'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(fw['evidence'])}</td></tr>"
                for fw in fwks
            ])

            sec_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(s['file'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(s['field'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(s['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #F87171;'>{html.escape(s['value'])}</td></tr>"
                for s in secrets
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Repository Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{stats.get('total_files', 0):,}</div><div class="metric-label">Total Files</div></div>
                    <div class="metric-card"><div class="metric-value">{stats.get('source_files', 0):,}</div><div class="metric-label">Source Files</div></div>
                    <div class="metric-card"><div class="metric-value">{stats.get('test_files', 0):,}</div><div class="metric-label">Test Files</div></div>
                    <div class="metric-card"><div class="metric-value">{stats.get('configuration_files', 0):,}</div><div class="metric-label">Config Files</div></div>
                </div>
            </div>
            <div class="section"><h2>Polyglot Languages Breakdown</h2><table><thead><tr><th>Language</th><th>Files</th><th>Lines</th><th>Share</th><th>Parser Support</th></tr></thead><tbody>{lang_rows}</tbody></table></div>
            <div class="section"><h2>Detected Frameworks & Tech Stack</h2><table><thead><tr><th>Framework</th><th>Language</th><th>Version</th><th>Evidence File</th></tr></thead><tbody>{fwk_rows}</tbody></table></div>
            <div class="section"><h2>Secret Safety & Credentials Redaction Audit</h2><table><thead><tr><th>Config File</th><th>Field</th><th>Status</th><th>Sanitized Value</th></tr></thead><tbody>{sec_rows}</tbody></table></div>
            """

        elif d.phase_number == 2 and "parsing_summary" in p_data:
            ps = p_data.get("parsing_summary", {})
            p_inv = p_data.get("parser_inventory", [])
            st_stats = p_data.get("structural_stats", {})
            errs = p_data.get("parse_errors", [])

            parser_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(pi['language'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(pi['parser'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #34D399;'>v{html.escape(pi['version'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(pi['status'])}</span></td></tr>"
                for pi in p_inv
            ])

            err_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(e['file'])} (L{e['line']}:C{e['column']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(e['error_code'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(e['message'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(e['parser'])}</td></tr>"
                for e in errs
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>AST/CST Parsing Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{ps.get('parsed_successfully', 0):,}</div><div class="metric-label">Parsed Successfully</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{st_stats.get('total_ast_nodes', 0):,}</div><div class="metric-label">AST Nodes</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{st_stats.get('classes_count', 0):,}</div><div class="metric-label">Classes Extracted</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{st_stats.get('functions_count', 0):,}</div><div class="metric-label">Functions Extracted</div></div>
                </div>
            </div>
            <div class="section"><h2>Pluggable Parser Registry</h2><table><thead><tr><th>Language</th><th>Parser</th><th>Version</th><th>Status</th></tr></thead><tbody>{parser_rows}</tbody></table></div>
            {f'<div class="section"><h2>Syntax Errors & Parse Diagnostics</h2><table><thead><tr><th>File & Location</th><th>Error Code</th><th>Message</th><th>Parser</th></tr></thead><tbody>{err_rows}</tbody></table></div>' if err_rows else ''}
            """

        elif d.phase_number == 3 and "symbol_summary" in p_data:
            ss = p_data.get("symbol_summary", {})
            s_inv = p_data.get("symbol_inventory", {})
            ref_res = p_data.get("reference_resolution", {})
            scope_an = p_data.get("scope_analysis", {})
            inh_graph = p_data.get("inheritance_graph", {})
            unres = p_data.get("unresolved_references", [])

            unres_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(u['file'])} (L{u['line']}:C{u['column']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(u['referenced_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(u['reason'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(u['status'])}</span></td></tr>"
                for u in unres
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Symbol Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{ss.get('total_symbols', 0):,}</div><div class="metric-label">Total Indexed Symbols</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{ss.get('definitions', 0):,}</div><div class="metric-label">Symbol Definitions</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{ref_res.get('resolved', 0):,}</div><div class="metric-label">Resolved References ({ref_res.get('resolution_coverage_pct', 0)}%)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{scope_an.get('total_scopes', 0):,}</div><div class="metric-label">Lexical Scopes</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Symbol Taxonomy Inventory</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{s_inv.get('classes', 0):,}</div><div class="metric-label">Classes</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{s_inv.get('functions', 0):,}</div><div class="metric-label">Functions</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{s_inv.get('methods', 0):,}</div><div class="metric-label">Methods</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{s_inv.get('variables', 0):,}</div><div class="metric-label">Variables</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Diagnostic Unresolved References</h2><table><thead><tr><th>File & Location</th><th>Referenced Symbol</th><th>Failure Reason</th><th>Status</th></tr></thead><tbody>{unres_rows}</tbody></table></div>' if unres_rows else ''}
            """

        elif d.phase_number == 4 and "call_graph_summary" in p_data:
            cg_sum = p_data.get("call_graph_summary", {})
            gt = p_data.get("graph_topology", {})
            res_m = p_data.get("resolution_metrics", {})
            hotspots = p_data.get("call_hotspots", [])
            unres_calls = p_data.get("unresolved_calls", [])

            hotspot_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(h['symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(h['file'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{h['fan_in']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{h['fan_out']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(h['role'])}</td></tr>"
                for h in hotspots
            ])

            unres_call_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(u['file'])} (L{u['line']}:C{u['column']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(u['caller'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #F87171;'>{html.escape(u['callee_expression'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(u['reason'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(u['status'])}</span></td></tr>"
                for u in unres_calls
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Call Graph Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{cg_sum.get('total_callable_nodes', 0):,}</div><div class="metric-label">Callable Nodes</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{cg_sum.get('total_call_sites', 0):,}</div><div class="metric-label">Call Sites</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{cg_sum.get('total_call_edges', 0):,}</div><div class="metric-label">Call Edges ({res_m.get('resolution_rate_pct', 0)}% resolved)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{gt.get('entry_point_count', 0):,}</div><div class="metric-label">Application Entry Points</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Graph Topology & Call Metrics</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{gt.get('max_fan_in', 0)}</div><div class="metric-label">Max Fan-In</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{gt.get('max_fan_out', 0)}</div><div class="metric-label">Max Fan-Out</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{gt.get('max_call_depth', 0)}</div><div class="metric-label">Max Call Depth</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F87171;">{gt.get('cycle_count', 0)}</div><div class="metric-label">Dependency Cycles</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Call Hotspots (Fan-In / Fan-Out)</h2><table><thead><tr><th>Callable Symbol</th><th>File Path</th><th>Fan-In</th><th>Fan-Out</th><th>Architectural Role</th></tr></thead><tbody>{hotspot_rows}</tbody></table></div>' if hotspot_rows else ''}
            {f'<div class="section"><h2>Diagnostic Unresolved Calls</h2><table><thead><tr><th>File & Location</th><th>Caller</th><th>Callee Expression</th><th>Failure Reason</th><th>Status</th></tr></thead><tbody>{unres_call_rows}</tbody></table></div>' if unres_call_rows else ''}
            """

        elif d.phase_number == 5 and "cfg_summary" in p_data:
            cfg_sum = p_data.get("cfg_summary", {})
            cm = p_data.get("complexity_metrics", {})
            hotspots = p_data.get("complexity_hotspots", [])
            unreachable_blocks = p_data.get("unreachable_code_blocks", [])

            hotspot_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(h['symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(h['file'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{h['cyclomatic_complexity']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{h['nesting_depth']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{h['branch_count']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(h['risk_level'])}</span></td></tr>"
                for h in hotspots
            ])

            unreachable_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(u['file'])} (L{u['line']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(u['enclosing_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(u['reason'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #374151; color: #9CA3AF; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(u['status'])}</span></td></tr>"
                for u in unreachable_blocks
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Control Flow Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{cfg_sum.get('total_cfgs', 0):,}</div><div class="metric-label">Control Flow Graphs</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{cfg_sum.get('basic_blocks', 0):,}</div><div class="metric-label">Basic Blocks</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{cfg_sum.get('control_edges', 0):,}</div><div class="metric-label">Control Edges</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{cfg_sum.get('decisions', 0):,}</div><div class="metric-label">Decisions / Branches ({cfg_sum.get('branches', 0):,})</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Complexity & Risk Metrics</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{cm.get('avg_cyclomatic_complexity', 0)}</div><div class="metric-label">Avg Cyclomatic Complexity</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{cm.get('max_cyclomatic_complexity', 0)}</div><div class="metric-label">Max Cyclomatic Complexity</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{cm.get('avg_nesting_depth', 0)}</div><div class="metric-label">Avg Nesting Depth</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F87171;">{cm.get('high_risk_functions_count', 0)}</div><div class="metric-label">High-Risk Functions</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Cyclomatic Complexity Hotspots</h2><table><thead><tr><th>Callable Symbol</th><th>File Path</th><th>Complexity</th><th>Nesting</th><th>Branches</th><th>Risk Level</th></tr></thead><tbody>{hotspot_rows}</tbody></table></div>' if hotspot_rows else ''}
            {f'<div class="section"><h2>Statically Unreachable Code Blocks</h2><table><thead><tr><th>File & Location</th><th>Enclosing Symbol</th><th>Unreachability Reason</th><th>Status</th></tr></thead><tbody>{unreachable_rows}</tbody></table></div>' if unreachable_rows else ''}
            """

        elif d.phase_number == 6 and "data_flow_summary" in p_data:
            df_sum = p_data.get("data_flow_summary", {})
            du = p_data.get("def_use_metrics", {})
            ss = p_data.get("source_sink_metrics", {})
            sens = p_data.get("sensitive_flows", [])
            hotspots = p_data.get("data_hotspots", [])

            sens_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(s['category'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(s['source'])} ({html.escape(s['source_file'])}:L{s['source_line']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(s['transformation_chain'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(s['sink'])} ({html.escape(s['sink_file'])}:L{s['sink_line']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(s['redact_status'])}</span></td></tr>"
                for s in sens
            ])

            hotspot_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(h['symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(h['file'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{h['definitions_count']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{h['uses_count']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #C084FC;'>{h['downstream_sinks']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(h['reason'])}</td></tr>"
                for h in hotspots
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Data Flow Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{df_sum.get('total_data_nodes', 0):,}</div><div class="metric-label">Data Flow Nodes</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{df_sum.get('total_data_edges', 0):,}</div><div class="metric-label">Data Flow Edges</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{du.get('def_use_chains', 0):,}</div><div class="metric-label">Def-Use Chains ({df_sum.get('resolution_rate_pct', 0)}% resolved)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{ss.get('source_to_sink_paths', 0):,}</div><div class="metric-label">Source-to-Sink Taint Paths</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Data Sources & Sinks Overview</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{ss.get('total_sources', 0)}</div><div class="metric-label">Detected Data Sources</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{ss.get('total_sinks', 0)}</div><div class="metric-label">Detected Data Sinks</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{ss.get('http_sources', 0)} / {ss.get('db_sinks', 0)}</div><div class="metric-label">HTTP Sources / DB Sinks</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F87171;">{len(sens)}</div><div class="metric-label">Sensitive Data Paths</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Sensitive Data Flow & Secret Redaction Audit</h2><table><thead><tr><th>Category</th><th>Source Location</th><th>Transformations</th><th>Sink Location</th><th>Redaction Status</th></tr></thead><tbody>{sens_rows}</tbody></table></div>' if sens_rows else ''}
            {f'<div class="section"><h2>Data Flow Risk Hotspots</h2><table><thead><tr><th>Data Symbol</th><th>File Path</th><th>Defs</th><th>Uses</th><th>Sinks</th><th>Architectural Reason</th></tr></thead><tbody>{hotspot_rows}</tbody></table></div>' if hotspot_rows else ''}
            """

        elif d.phase_number == 7 and "uckg_summary" in p_data:
            uckg = p_data.get("uckg_summary", {})
            e_tax = p_data.get("entity_taxonomy", {})
            r_tax = p_data.get("relationship_taxonomy", {})
            g_qual = p_data.get("graph_quality", {})
            hotspots = p_data.get("hotspots", [])
            conflicts = p_data.get("conflicts", [])

            hotspot_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(h['name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(h['file'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{h['degree']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>In: {h['in_degree']} / Out: {h['out_degree']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(h['reason'])}</td></tr>"
                for h in hotspots
            ])

            conflict_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(c['conflict_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(c['entity_or_rel'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(c['phase_a'])} vs {html.escape(c['phase_b'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(c['description'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(c['resolution'])}</span></td></tr>"
                for c in conflicts
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Unified Software Knowledge Graph Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{uckg.get('total_canonical_entities', 0):,}</div><div class="metric-label">Canonical Entities</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{uckg.get('total_unified_relationships', 0):,}</div><div class="metric-label">Unified Relationships</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{uckg.get('cross_phase_links', 0):,}</div><div class="metric-label">Cross-Phase Graph Links ({uckg.get('resolution_coverage_pct', 0)}% resolved)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{uckg.get('graph_provenance_rate_pct', 0)}%</div><div class="metric-label">Provenance Traceability</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Graph Health & Data Quality</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{g_qual.get('integrity_score_pct', 0)}%</div><div class="metric-label">Integrity Score</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{g_qual.get('completeness_score_pct', 0)}%</div><div class="metric-label">Completeness Score</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{g_qual.get('conflict_count', 0)}</div><div class="metric-label">Detected Conflicts</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{g_qual.get('orphan_entities_count', 0)}</div><div class="metric-label">Orphan Entities</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Architectural Centrality Hotspots</h2><table><thead><tr><th>Entity Name</th><th>File Path</th><th>Centrality Degree</th><th>In/Out Degree</th><th>Architectural Reason</th></tr></thead><tbody>{hotspot_rows}</tbody></table></div>' if hotspot_rows else ''}
            {f'<div class="section"><h2>Graph Conflicts & Diagnostics Audit</h2><table><thead><tr><th>Conflict ID</th><th>Target Entity / Edge</th><th>Phase Discrepancy</th><th>Description</th><th>Resolution</th></tr></thead><tbody>{conflict_rows}</tbody></table></div>' if conflict_rows else ''}
            """

        elif d.phase_number == 8 and "logic_summary" in p_data:
            ls = p_data.get("logic_summary", {})
            rules = p_data.get("rules", [])
            decisions = p_data.get("decisions", [])
            policies = p_data.get("policies", [])
            transitions = p_data.get("state_transitions", [])
            workflows = p_data.get("workflows", [])
            conflicts = p_data.get("conflicts", [])
            smells = p_data.get("logic_smells", [])

            rule_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(r['id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(r['name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(r['rule_type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(r['condition'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #A7F3D0;'>{html.escape(r['outcome'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(r['source_file'])}:L{r['source_line']}</td></tr>"
                for r in rules
            ])

            conflict_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(c['conflict_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(c['rule_a'])} vs {html.escape(c['rule_b'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(c['difference'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(c['evidence'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(c['severity'])}</span></td></tr>"
                for c in conflicts
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Logic Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{ls.get('total_rules', 0):,}</div><div class="metric-label">Static Logic Rules</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{ls.get('total_decisions', 0):,}</div><div class="metric-label">Decision Points ({ls.get('total_conditions', 0):,} conditions)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{ls.get('total_policies', 0):,} / {ls.get('total_validations', 0):,}</div><div class="metric-label">Policies / Validation Gates</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{ls.get('total_states', 0):,} / {ls.get('total_workflows', 0):,}</div><div class="metric-label">States / Workflows ({ls.get('resolution_rate_pct', 0)}% resolved)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Extracted Logic Rules &amp; Predicates</h2><table><thead><tr><th>Rule ID</th><th>Rule Name</th><th>Type</th><th>Condition Predicate</th><th>Outcome</th><th>Source Location</th></tr></thead><tbody>{rule_rows}</tbody></table></div>' if rule_rows else ''}
            {f'<div class="section"><h2>Logic Conflicts &amp; Diagnostics Audit</h2><table><thead><tr><th>Conflict ID</th><th>Rule Discrepancy</th><th>Difference Description</th><th>Evidence Location</th><th>Severity</th></tr></thead><tbody>{conflict_rows}</tbody></table></div>' if conflict_rows else ''}
            """

        elif d.phase_number == 9 and "reasoning_summary" in p_data:
            rs = p_data.get("reasoning_summary", {})
            rm = p_data.get("retrieval_metrics", {})
            claims = p_data.get("claim_validation_audit", [])
            traces = p_data.get("sample_reasoning_traces", [])

            claim_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(c['claim_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(c['statement'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(c['claim_type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: {'#064E3B' if c['validation_status'] == 'SUPPORTED' else '#7F1D1D'}; color: {'#34D399' if c['validation_status'] == 'SUPPORTED' else '#FCA5A5'}; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(c['validation_status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(c['reason'])}</td></tr>"
                for c in claims
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>AI Software Reasoning Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{rs.get('total_queries_evaluated', 0):,}</div><div class="metric-label">Queries Evaluated</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{rs.get('validated_claims', 0):,} / {rs.get('raw_claims_extracted', 0):,}</div><div class="metric-label">Validated Claims ({rs.get('rejected_claims', 0)} rejected)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{rs.get('citation_binding_rate_pct', 0)}%</div><div class="metric-label">Citation Binding Rate</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{rs.get('avg_latency_ms', 0)} ms</div><div class="metric-label">Avg Query Latency</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Graph-RAG Retrieval &amp; Evidence Bundling</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{rm.get('symbols_retrieved', 0):,}</div><div class="metric-label">Symbols Retrieved</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{rm.get('graph_nodes_retrieved', 0):,}</div><div class="metric-label">UCKG Nodes ({rm.get('graph_edges_retrieved', 0):,} edges)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{rm.get('logic_findings_retrieved', 0):,}</div><div class="metric-label">Logic Findings</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{rm.get('hybrid_ranking_precision_pct', 0)}%</div><div class="metric-label">Hybrid Ranking Precision</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Claim Validation &amp; Zero-Hallucination Audit</h2><table><thead><tr><th>Claim ID</th><th>AI Statement</th><th>Type</th><th>Validation Status</th><th>Evidence Audit Reason</th></tr></thead><tbody>{claim_rows}</tbody></table></div>' if claim_rows else ''}
            """

        elif d.phase_number == 10 and "qa_summary" in p_data:
            qs = p_data.get("qa_summary", {})
            risks = p_data.get("qa_risks", [])
            gaps = p_data.get("qa_gaps", [])
            reqs = p_data.get("qa_requirements", [])

            risk_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(r['entity_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(r['entity_type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{r['risk_score']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: {'#7F1D1D' if r['risk_level'] == 'CRITICAL' else '#78350F'}; color: {'#FCA5A5' if r['risk_level'] == 'CRITICAL' else '#FCD34D'}; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(r['risk_level'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(r['explanation'])}</td></tr>"
                for r in risks
            ])

            gap_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(g['id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(g['title'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(g['gap_type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: {'#7F1D1D' if g['severity'] == 'CRITICAL' else '#78350F'}; color: {'#FCA5A5' if g['severity'] == 'CRITICAL' else '#FCD34D'}; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(g['severity'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(g['description'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(g['recommended_scenario'])}</td></tr>"
                for g in gaps
            ])

            req_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(rq['id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(rq['title'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(rq['requirement_type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(rq['priority'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #A7F3D0;'>{html.escape(rq['status'])}</td></tr>"
                for rq in reqs
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>QA Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{qs.get('total_testable_entities', 0):,}</div><div class="metric-label">Testable Code Entities</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{qs.get('total_requirements', 0):,}</div><div class="metric-label">Requirements Mapped</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{qs.get('total_tests', 0):,}</div><div class="metric-label">Discovered Tests ({qs.get('static_coverage_pct', 0)}% coverage)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F87171;">{qs.get('total_gaps', 0):,}</div><div class="metric-label">Test Coverage Gaps ({qs.get('critical_gaps_count', 0)} critical)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>14-Factor QA Risk Evaluator</h2><table><thead><tr><th>Entity Name</th><th>Type</th><th>Risk Score</th><th>Risk Level</th><th>Risk Factors Explanation</th></tr></thead><tbody>{risk_rows}</tbody></table></div>' if risk_rows else ''}
            {f'<div class="section"><h2>Test Gap Categorizer &amp; Missing Coverage</h2><table><thead><tr><th>Gap ID</th><th>Title</th><th>Gap Type</th><th>Severity</th><th>Description</th><th>Recommended Test Scenario</th></tr></thead><tbody>{gap_rows}</tbody></table></div>' if gap_rows else ''}
            {f'<div class="section"><h2>Requirement Traceability Catalog</h2><table><thead><tr><th>Req ID</th><th>Requirement Title</th><th>Type</th><th>Priority</th><th>Traceability Status</th></tr></thead><tbody>{req_rows}</tbody></table></div>' if req_rows else ''}
            """

        elif d.phase_number == 11 and "test_generation_summary" in p_data:
            tgs = p_data.get("test_generation_summary", {})
            designs = p_data.get("test_designs", [])
            arts = p_data.get("generated_artifacts", [])
            datasets = p_data.get("synthetic_datasets", [])

            design_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(ds['id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(ds['target_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(ds['test_type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(ds['framework'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #A7F3D0;'>{ds['scenarios_count']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(ds['strategy'])}</td></tr>"
                for ds in designs
            ])

            art_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(a['id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(a['target_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(a['type'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(a['file_path'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: {'#064E3B' if a['status'] == 'APPROVED' else '#78350F'}; color: {'#34D399' if a['status'] == 'APPROVED' else '#FCD34D'}; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(a['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #34D399; font-weight: bold;'>{'PASS' if a['syntax_valid'] else 'FAIL'}</td></tr>"
                for a in arts
            ])

            ds_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(dset['dataset_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(dset['name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-mono text-xs; color: #F59E0B;'>{html.escape(dset['boundary_type'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(dset['validity'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(dset['sample_values'])}</td></tr>"
                for dset in datasets
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Test Generation Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{tgs.get('total_test_designs', 0):,}</div><div class="metric-label">Test Designs</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{tgs.get('total_scenarios_generated', 0):,}</div><div class="metric-label">Scenarios Synthesized</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #A7F3D0;">{tgs.get('total_artifacts_generated', 0):,}</div><div class="metric-label">Generated Code Artifacts</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{tgs.get('approved_artifacts_count', 0):,} / {tgs.get('total_artifacts_generated', 0):,}</div><div class="metric-label">Approved Artifacts ({tgs.get('syntax_validation_pass_rate_pct', 0)}% valid)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Multi-Strategy Test Design Inventory</h2><table><thead><tr><th>Design ID</th><th>Target Symbol</th><th>Test Type</th><th>Framework</th><th>Scenarios</th><th>Design Strategy</th></tr></thead><tbody>{design_rows}</tbody></table></div>' if design_rows else ''}
            {f'<div class="section"><h2>Generated Executable Test Code Artifacts</h2><table><thead><tr><th>Artifact ID</th><th>Target Symbol</th><th>Type</th><th>Generated File Path</th><th>Review Status</th><th>AST Syntax</th></tr></thead><tbody>{art_rows}</tbody></table></div>' if art_rows else ''}
            {f'<div class="section"><h2>Synthetic Test Datasets &amp; Boundary Table</h2><table><thead><tr><th>Dataset ID</th><th>Dataset Name</th><th>Boundary Type</th><th>Validity</th><th>Sample Values</th></tr></thead><tbody>{ds_rows}</tbody></table></div>' if ds_rows else ''}
            """

        elif d.phase_number == 12 and "execution_summary" in p_data:
            es = p_data.get("execution_summary", {})
            safety = p_data.get("safety_audit", [])
            failures = p_data.get("runtime_failures", [])
            flaky = p_data.get("flaky_assessments", [])
            cov = p_data.get("coverage_summary", [])

            safety_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(s['rule_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(s['target_type'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(s['rule_description'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{s['evaluations_count']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(s['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(s['verdict'])}</td></tr>"
                for s in safety
            ])

            fail_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(f['test_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(f['test_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(f['category'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(f['target_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(f['error_message'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{f['duration_ms']} ms</td></tr>"
                for f in failures
            ])

            flaky_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(fl['test_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(fl['test_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-weight: bold; color: #FCA5A5;'>{html.escape(fl['attempt_sequence'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #78350F; color: #FCD34D; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(fl['flaky_status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{fl['confidence']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(fl['reason'])}</td></tr>"
                for fl in flaky
            ])

            cov_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-weight: bold; color: #38BDF8;'>{html.escape(c['module'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{c['lines_covered']} / {c['lines_total']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{c['line_coverage_pct']}%</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{c['branches_covered']} / {c['branches_total']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #A7F3D0;'>{c['branch_coverage_pct']}%</td></tr>"
                for c in cov
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Runtime Test Execution Intelligence Baseline</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{es.get('total_tests_executed', 0):,}</div><div class="metric-label">Executed Tests</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{es.get('passed_tests_count', 0):,}</div><div class="metric-label">Passed Tests ({es.get('pass_rate_pct', 0)}%)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F87171;">{es.get('failed_tests_count', 0):,}</div><div class="metric-label">Failed Tests</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{es.get('runtime_coverage_line_pct', 0)}%</div><div class="metric-label">Line Coverage ({es.get('runtime_coverage_branch_pct', 0)}% branch)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Process Sandbox &amp; Execution Safety Audit</h2><table><thead><tr><th>Rule ID</th><th>Target Type</th><th>Description</th><th>Evaluations</th><th>Status</th><th>Verdict</th></tr></thead><tbody>{safety_rows}</tbody></table></div>' if safety_rows else ''}
            {f'<div class="section"><h2>Runtime Failure Classification &amp; Observations</h2><table><thead><tr><th>Test ID</th><th>Test Name</th><th>Category</th><th>Target Symbol</th><th>Error Message</th><th>Duration</th></tr></thead><tbody>{fail_rows}</tbody></table></div>' if fail_rows else ''}
            {f'<div class="section"><h2>Flaky Test Assessment &amp; Attempt History</h2><table><thead><tr><th>Test ID</th><th>Test Name</th><th>Attempt Sequence</th><th>Flaky Status</th><th>Confidence</th><th>Reason</th></tr></thead><tbody>{flaky_rows}</tbody></table></div>' if flaky_rows else ''}
            {f'<div class="section"><h2>Runtime Line &amp; Branch Coverage Summary</h2><table><thead><tr><th>Module</th><th>Lines Covered</th><th>Line Coverage %</th><th>Branches Covered</th><th>Branch Coverage %</th></tr></thead><tbody>{cov_rows}</tbody></table></div>' if cov_rows else ''}
            """

        elif d.phase_number == 13 and "defect_summary" in p_data:
            ds = p_data.get("defect_summary", {})
            rc = p_data.get("root_causes", [])
            clusters = p_data.get("failure_clusters", [])
            regressions = p_data.get("regressions", [])
            repairs = p_data.get("repair_candidates", [])

            rc_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(r['candidate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(r['target_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(r['file_path'])}:L{r['line_number']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(r['hypothesis'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(r['severity'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(r['priority'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{r['confidence']}</td></tr>"
                for r in rc
            ])

            cluster_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(cl['cluster_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(cl['name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{cl['failures_count']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #38BDF8;'>{html.escape(cl['primary_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(cl['common_call_path'])}</td></tr>"
                for cl in clusters
            ])

            reg_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(rg['defect_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(rg['target_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #34D399;'>{html.escape(rg['first_passing_revision'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #F87171;'>{html.escape(rg['first_failing_revision'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(rg['regression_origin'])}</td></tr>"
                for rg in regressions
            ])

            repair_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(rp['candidate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #38BDF8;'>{html.escape(rp['suspected_file'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(rp['suspected_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(rp['problem_summary'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #A7F3D0; font-size: 11px;'>{html.escape(rp['expected_behavior'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{rp['confidence']}</td></tr>"
                for rp in repairs
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Defect Intelligence Baseline Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{ds.get('total_failures_ingested', 0):,}</div><div class="metric-label">Failures Ingested</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{ds.get('failure_clusters_count', 0):,}</div><div class="metric-label">Failure Clusters</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F87171;">{ds.get('total_defects_triaged', 0):,}</div><div class="metric-label">Defects Triaged ({ds.get('critical_severity_count', 0)} critical)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{ds.get('repair_candidates_generated_count', 0):,}</div><div class="metric-label">Repair Candidates ({ds.get('reproducibility_rate_pct', 0)}% repro)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Graph-Grounded Root Cause Candidates</h2><table><thead><tr><th>Candidate ID</th><th>Target Symbol</th><th>File &amp; Line</th><th>Root Cause Hypothesis</th><th>Severity</th><th>Priority</th><th>Confidence</th></tr></thead><tbody>{rc_rows}</tbody></table></div>' if rc_rows else ''}
            {f'<div class="section"><h2>Failure Cluster &amp; Call Path Analysis</h2><table><thead><tr><th>Cluster ID</th><th>Cluster Name</th><th>Failures</th><th>Primary Symbol</th><th>Common Call Path</th></tr></thead><tbody>{cluster_rows}</tbody></table></div>' if cluster_rows else ''}
            {f'<div class="section"><h2>Regression &amp; Revision Observations</h2><table><thead><tr><th>Defect ID</th><th>Target Symbol</th><th>First Passing Revision</th><th>First Failing Revision</th><th>Regression Origin</th></tr></thead><tbody>{reg_rows}</tbody></table></div>' if reg_rows else ''}
            {f'<div class="section"><h2>Phase 14 Repair Candidate Handoff Inventory</h2><table><thead><tr><th>Repair ID</th><th>Suspected File</th><th>Suspected Symbol</th><th>Problem Summary</th><th>Expected Behavior</th><th>Confidence</th></tr></thead><tbody>{repair_rows}</tbody></table></div>' if repair_rows else ''}
            """

        elif d.phase_number == 14 and "repair_summary" in p_data:
            rs = p_data.get("repair_summary", {})
            strategies = p_data.get("repair_strategies", [])
            validations = p_data.get("patch_validations", [])
            risks = p_data.get("patch_risks", [])
            reviews = p_data.get("review_audits", [])

            strat_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(s['candidate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(s['strategy_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(s['target_symbol'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(s['file_path'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(s['rationale'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{s['confidence']}</td></tr>"
                for s in strategies
            ])

            val_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(v['candidate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{'✓ PASS' if v['syntax_valid'] else '✗ FAIL'}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{'✓ PASS' if v['symbol_valid'] else '✗ FAIL'}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{'✓ PASS' if v['build_valid'] else '✗ FAIL'}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{'✓ PASS' if v['targeted_tests_passed'] else '✗ FAIL'}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{'✓ PASS' if v['regression_tests_passed'] else '✗ FAIL'}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{'✓ PASS' if v['security_passed'] else '✗ FAIL'}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(v['verification_level'])}</span></td></tr>"
                for v in validations
            ])

            risk_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(r['candidate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{r['lines_changed']} lines</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{r['risk_score']} / 10</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(r['risk_level'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #A7F3D0;'>{r['quality_score']} / 100</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(r['blast_radius'])}</td></tr>"
                for r in risks
            ])

            rev_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(rv['repair_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #38BDF8;'>{html.escape(rv['candidate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(rv['action'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #C084FC;'>{html.escape(rv['reviewed_by'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(rv['comments'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; color: #34D399; font-size: 11px;'>{html.escape(rv['rollback_status'])}</td></tr>"
                for rv in reviews
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Intelligent Repair Baseline Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{rs.get('total_repair_requests', 0):,}</div><div class="metric-label">Repair Requests</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{rs.get('repair_candidates_generated', 0):,}</div><div class="metric-label">Candidates Generated</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{rs.get('patches_approved_count', 0):,} / {rs.get('patches_validated_count', 0):,}</div><div class="metric-label">Approved Patches ({rs.get('verification_rate_pct', 0)}% verified)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{rs.get('rollbacks_available_count', 0):,}</div><div class="metric-label">Rollbacks Available</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Repair Strategy &amp; Hypothesis Inventory</h2><table><thead><tr><th>Candidate ID</th><th>Strategy</th><th>Target Symbol</th><th>File Path</th><th>Rationale</th><th>Confidence</th></tr></thead><tbody>{strat_rows}</tbody></table></div>' if strat_rows else ''}
            {f'<div class="section"><h2>Patch Safety &amp; Multi-Stage Validation Audit</h2><table><thead><tr><th>Candidate ID</th><th>Syntax</th><th>Symbol</th><th>Build</th><th>Target Tests</th><th>Regression</th><th>Security</th><th>Verification Level</th></tr></thead><tbody>{val_rows}</tbody></table></div>' if val_rows else ''}
            {f'<div class="section"><h2>Patch Risk &amp; Quality Assessment Table</h2><table><thead><tr><th>Candidate ID</th><th>Lines Changed</th><th>Risk Score</th><th>Risk Level</th><th>Quality Score</th><th>Blast Radius</th></tr></thead><tbody>{risk_rows}</tbody></table></div>' if risk_rows else ''}
            {f'<div class="section"><h2>Human Review &amp; Rollback Audit Log</h2><table><thead><tr><th>Repair ID</th><th>Candidate ID</th><th>Action</th><th>Reviewed By</th><th>Comments</th><th>Rollback Readiness</th></tr></thead><tbody>{rev_rows}</tbody></table></div>' if rev_rows else ''}
            """

        elif d.phase_number == 15 and "quality_summary" in p_data:
            qs = p_data.get("quality_summary", {})
            scorecard = p_data.get("quality_scorecard", [])
            gates = p_data.get("gate_evaluations", [])
            hotspots = p_data.get("quality_hotspots", [])
            recs = p_data.get("quality_recommendations", [])

            score_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(sc['dimension'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{sc['score']} / 100</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(sc['trend'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(sc['confidence'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(sc['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(sc['key_metric'])}</td></tr>"
                for sc in scorecard
            ])

            gate_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(g['rule_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(g['rule_type'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{g['threshold_value']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-weight: bold;'>{g['actual_value']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(g['decision'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(g['explanation'])}</td></tr>"
                for g in gates
            ])

            hotspot_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(hs['hotspot_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(hs['component_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{hs['risk_score']} / 10</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{hs['complexity']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(hs['change_frequency'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{html.escape(hs['test_coverage'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(hs['recommendation'])}</td></tr>"
                for hs in hotspots
            ])

            rec_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(rc['recommendation_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(rc['priority'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(rc['target_component'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #1E3A8A; color: #93C5FD; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(rc['category'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(rc['rationale'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #A7F3D0; font-size: 11px;'>{html.escape(rc['expected_benefit'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(rc['status'])}</span></td></tr>"
                for rc in recs
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Continuous Quality Intelligence Baseline Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{qs.get('total_change_events_ingested', 0):,}</div><div class="metric-label">SCM Events Ingested</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{qs.get('quality_pipelines_executed', 0):,}</div><div class="metric-label">Pipelines Executed</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{qs.get('overall_quality_score', 0)} / 100</div><div class="metric-label">Quality Score ({qs.get('overall_gate_decision', 'UNKNOWN')} Gate)</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{qs.get('gates_passed_count', 0):,} / {qs.get('active_quality_gates_count', 0):,}</div><div class="metric-label">Gates Passed ({qs.get('quality_hotspots_count', 0)} hotspots)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Quality Dimension Scorecard &amp; Trends</h2><table><thead><tr><th>Dimension</th><th>Score</th><th>Trend</th><th>Confidence</th><th>Status</th><th>Key Metric</th></tr></thead><tbody>{score_rows}</tbody></table></div>' if score_rows else ''}
            {f'<div class="section"><h2>Quality Gate Evaluation Audit</h2><table><thead><tr><th>Gate Rule</th><th>Rule Type</th><th>Threshold</th><th>Actual</th><th>Decision</th><th>Explanation</th></tr></thead><tbody>{gate_rows}</tbody></table></div>' if gate_rows else ''}
            {f'<div class="section"><h2>Quality Regressions &amp; Emerging Hotspots</h2><table><thead><tr><th>Hotspot ID</th><th>Component</th><th>Risk Score</th><th>Complexity</th><th>Change Frequency</th><th>Coverage</th><th>Recommendation</th></tr></thead><tbody>{hotspot_rows}</tbody></table></div>' if hotspot_rows else ''}
            {f'<div class="section"><h2>Actionable Quality Recommendations</h2><table><thead><tr><th>Rec ID</th><th>Priority</th><th>Target Component</th><th>Category</th><th>Rationale</th><th>Expected Benefit</th><th>Status</th></tr></thead><tbody>{rec_rows}</tbody></table></div>' if rec_rows else ''}
            """

        elif d.phase_number == 16 and "release_summary" in p_data:
            rel = p_data.get("release_summary", {})
            scope = p_data.get("release_scope", {})
            factors = p_data.get("release_risk_factors", [])
            gates = p_data.get("quality_gates", [])
            apps = p_data.get("approvals", [])
            wvs = p_data.get("waivers", [])
            dec = p_data.get("decision_details", {})

            factor_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(rf['factor'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{rf['score']} / 100</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{rf['weight']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{rf['contribution']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(rf['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(rf['evidence'])}</td></tr>"
                for rf in factors
            ])

            gate_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(g['gate_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(g['gate_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #1E3A8A; color: #93C5FD; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(g['policy'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(g['threshold'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-weight: bold;'>{html.escape(g['observed'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: {'#064E3B' if g['status'] == 'PASS' else '#78350F'}; color: {'#34D399' if g['status'] == 'PASS' else '#FCD34D'}; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(g['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(g['evidence'])}</td></tr>"
                for g in gates
            ])

            app_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(a['role'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(a['approver'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(a['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(a['timestamp'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(a['notes'])}</td></tr>"
                for a in apps
            ])

            wv_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(w['waiver_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F59E0B;'>{html.escape(w['target_gate'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(w['waived_by'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(w['reason'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; color: #FCA5A5; font-size: 11px;'>{html.escape(w['residual_risk'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(w['expiration'])}</td></tr>"
                for w in wvs
            ])

            cond_items = "".join([
                f"<li style='margin-bottom: 4px;'>{html.escape(c)}</li>"
                for c in dec.get("release_conditions", [])
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Release Intelligence Baseline Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{html.escape(rel.get('version', 'N/A'))}</div><div class="metric-label">Release Candidate ({html.escape(rel.get('release_type', 'N/A'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{html.escape(rel.get('overall_release_decision', 'UNKNOWN'))}</div><div class="metric-label">Release Decision ({html.escape(rel.get('release_readiness_status', 'UNKNOWN'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{rel.get('release_risk_score', 0)} / 100</div><div class="metric-label">Release Risk ({html.escape(rel.get('release_risk_level', 'UNKNOWN'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{html.escape(rel.get('required_approvals_received', '0 / 0'))}</div><div class="metric-label">Stakeholder Approvals ({rel.get('active_waivers_count', 0)} waiver)</div></div>
                </div>
            </div>
            <div class="section">
                <h2>Release Scope &amp; Blast Radius Analysis</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{scope.get('changed_files_count', 0)}</div><div class="metric-label">Changed Files</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{scope.get('changed_symbols_count', 0)}</div><div class="metric-label">Changed Symbols</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #F59E0B;">{scope.get('directly_affected_entities', 0)}</div><div class="metric-label">Directly Affected Entities</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{scope.get('indirectly_affected_entities', 0)}</div><div class="metric-label">Indirectly Affected ({html.escape(scope.get('blast_radius', 'N/A'))})</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Multi-Factor Release Risk Breakdown</h2><table><thead><tr><th>Risk Factor</th><th>Score</th><th>Weight</th><th>Contribution</th><th>Status</th><th>Evidence</th></tr></thead><tbody>{factor_rows}</tbody></table></div>' if factor_rows else ''}
            {f'<div class="section"><h2>Release Quality Gate Evaluation Audit</h2><table><thead><tr><th>Gate ID</th><th>Gate Name</th><th>Policy</th><th>Threshold</th><th>Observed</th><th>Status</th><th>Evidence</th></tr></thead><tbody>{gate_rows}</tbody></table></div>' if gate_rows else ''}
            {f'<div class="section"><h2>Stakeholder Approvals Audit Log</h2><table><thead><tr><th>Role</th><th>Approver</th><th>Status</th><th>Timestamp</th><th>Notes</th></tr></thead><tbody>{app_rows}</tbody></table></div>' if app_rows else ''}
            {f'<div class="section"><h2>Active Quality Gate Waivers</h2><table><thead><tr><th>Waiver ID</th><th>Target Gate</th><th>Waived By</th><th>Reason</th><th>Residual Risk</th><th>Expiration</th></tr></thead><tbody>{wv_rows}</tbody></table></div>' if wv_rows else ''}
            <div class="section" style="background: #1E293B; border-left: 4px solid #34D399; padding: 16px; margin-top: 16px; border-radius: 4px;">
                <h3 style="margin-top: 0; color: #34D399;">Evidence-Backed Decision Rationale</h3>
                <p><strong>Decision:</strong> <span style="background: #064E3B; color: #34D399; padding: 2px 8px; border-radius: 4px; font-weight: bold;">{html.escape(dec.get('decision', 'UNKNOWN'))}</span></p>
                <p>{html.escape(dec.get('summary_rationale', ''))}</p>
                {f'<h4>Release Conditions:</h4><ul style="color: #CBD5E1; padding-left: 20px;">{cond_items}</ul>' if cond_items else ''}
            </div>
            """

        elif d.phase_number == 17 and "runtime_summary" in p_data:
            run = p_data.get("runtime_summary", {})
            card = p_data.get("health_scorecard", [])
            clusters = p_data.get("error_clusters", [])
            incidents = p_data.get("incidents", [])
            verifications = p_data.get("post_release_verification", [])
            recs = p_data.get("runtime_recommendations", [])

            card_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(sc['dimension'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{sc['score']} / 100</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(sc['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{html.escape(sc['confidence'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(sc['key_metric'])}</td></tr>"
                for sc in card
            ])

            err_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(e['cluster_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{html.escape(e['exception_type'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{e['occurrences']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(e['affected_service'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(e['mapped_symbol'])} ({html.escape(e['mapped_file'])}:L{e['mapped_line']})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #78350F; color: #FCD34D; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(e['severity'])}</span></td></tr>"
                for e in clusters
            ])

            inc_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(inc['incident_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #7F1D1D; color: #FCA5A5; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(inc['severity'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold;'>{html.escape(inc['title'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(inc['affected_component'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-size: 11px;'>{html.escape(inc['detected_at'])} ({inc['duration_minutes']}m)</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(inc['correlation_reason'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(inc['status'])}</span></td></tr>"
                for inc in incidents
            ])

            ver_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(v['verification_item'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(v['target_condition'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace; font-weight: bold; color: #34D399;'>{html.escape(v['observed_value'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(v['status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(v['notes'])}</td></tr>"
                for v in verifications
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Production Runtime Baseline Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value">{html.escape(run.get('environment_name', 'N/A'))}</div><div class="metric-label">Environment ({html.escape(run.get('release_version', 'N/A'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{html.escape(run.get('verification_status', 'UNKNOWN'))}</div><div class="metric-label">Deployment Status ({html.escape(run.get('deployment_strategy', 'N/A'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{run.get('overall_health_score', 0)} / 100</div><div class="metric-label">Production Health ({html.escape(run.get('production_health_status', 'UNKNOWN'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{run.get('telemetry_events_ingested', 0):,}</div><div class="metric-label">Telemetry Events ({run.get('active_error_clusters_count', 0)} error clusters)</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>10-Dimension Production Health Scorecard</h2><table><thead><tr><th>Health Dimension</th><th>Score</th><th>Status</th><th>Confidence</th><th>Key Metric</th></tr></thead><tbody>{card_rows}</tbody></table></div>' if card_rows else ''}
            {f'<div class="section"><h2>Runtime Error Clusters &amp; Symbol Mapping</h2><table><thead><tr><th>Cluster ID</th><th>Exception Type</th><th>Count</th><th>Service</th><th>Mapped Symbol &amp; Source File</th><th>Severity</th></tr></thead><tbody>{err_rows}</tbody></table></div>' if err_rows else ''}
            {f'<div class="section"><h2>Runtime Incident Correlation Audit</h2><table><thead><tr><th>Incident ID</th><th>Severity</th><th>Title</th><th>Component</th><th>Detected (Duration)</th><th>Correlation Rationale</th><th>Status</th></tr></thead><tbody>{inc_rows}</tbody></table></div>' if inc_rows else ''}
            {f'<div class="section"><h2>Post-Release Verification Audit</h2><table><thead><tr><th>Verification Item</th><th>Target Condition</th><th>Observed Value</th><th>Status</th><th>Notes</th></tr></thead><tbody>{ver_rows}</tbody></table></div>' if ver_rows else ''}
            """

        elif d.phase_number == 18 and "predictive_summary" in p_data:
            pred = p_data.get("predictive_summary", {})
            defects = p_data.get("defect_predictions", [])
            regressions = p_data.get("regression_predictions", [])
            hotspots = p_data.get("predictive_hotspots", [])
            priorities = p_data.get("predictive_test_priorities", [])
            models = p_data.get("model_health", [])
            recs = p_data.get("preventive_recommendations", [])

            defect_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(d_item['entity_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(d_item['entity_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{d_item['predicted_defect_probability'] * 100:.1f}%</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #78350F; color: #FCD34D; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(d_item['risk_level'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'>{d_item['cyclomatic_complexity']} / {d_item['code_churn']} KLOC</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(d_item['recommended_action'])}</td></tr>"
                for d_item in defects
            ])

            hotspot_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(h['hotspot_id'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(h['entity_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #F87171;'>{h['predicted_risk_score']} / 100</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #78350F; color: #FCD34D; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(h['risk_level'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(h['primary_signals'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(h['recommended_action'])}</td></tr>"
                for h in hotspots
            ])

            prio_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #FCD34D;'>#{p_item['priority_rank']}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(p_item['test_name'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(p_item['test_suite'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(p_item['action_priority'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{p_item['value_score']} / 100</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-size: 11px;'>{html.escape(p_item['rationale'])}</td></tr>"
                for p_item in priorities
            ])

            model_rows = "".join([
                f"<tr><td style='padding: 8px; border-bottom: 1px solid #1F2937; font-family: monospace;'>{html.escape(m['model_id'])} ({html.escape(m['version'])})</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #38BDF8;'>{html.escape(m['model_type'])}</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #34D399;'>{m['precision'] * 100:.1f}% / {m['recall'] * 100:.1f}%</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937; font-weight: bold; color: #C084FC;'>{m['f1_score'] * 100:.1f}%</td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(m['feature_drift_status'])}</span></td>"
                f"<td style='padding: 8px; border-bottom: 1px solid #1F2937;'><span style='background: #064E3B; color: #34D399; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 11px;'>{html.escape(m['status'])}</span></td></tr>"
                for m in models
            ])

            phase_custom_html = f"""
            <div class="section">
                <h2>Predictive Quality Intelligence Summary</h2>
                <div class="metrics-grid" style="grid-template-columns: repeat(4, 1fr);">
                    <div class="metric-card"><div class="metric-value" style="color: #38BDF8;">{pred.get('overall_predictive_risk_score', 0)} / 100</div><div class="metric-label">Predictive Risk Index ({html.escape(pred.get('overall_predictive_risk_level', 'LOW'))})</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #34D399;">{html.escape(pred.get('defect_density_forecast', 'N/A'))}</div><div class="metric-label">Defect Density Forecast</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #FCD34D;">{pred.get('predicted_regression_probability', 0) * 100:.1f}%</div><div class="metric-label">Predicted PR Regression Risk</div></div>
                    <div class="metric-card"><div class="metric-value" style="color: #C084FC;">{html.escape(pred.get('model_confidence', 'HIGH'))}</div><div class="metric-label">Model Confidence ({html.escape(pred.get('active_model_version', 'v2.1.0'))})</div></div>
                </div>
            </div>
            {f'<div class="section"><h2>Predictive Risk Hotspots</h2><table><thead><tr><th>Hotspot ID</th><th>Entity Name</th><th>Predicted Risk Score</th><th>Risk Level</th><th>Primary Signals</th><th>Recommended Action</th></tr></thead><tbody>{hotspot_rows}</tbody></table></div>' if hotspot_rows else ''}
            {f'<div class="section"><h2>Defect Density &amp; Component Risk Predictions</h2><table><thead><tr><th>Entity Name</th><th>File / Symbol ID</th><th>Defect Probability</th><th>Risk Level</th><th>Complexity / Churn</th><th>Recommended Action</th></tr></thead><tbody>{defect_rows}</tbody></table></div>' if defect_rows else ''}
            {f'<div class="section"><h2>Predictive Test Prioritization Suite</h2><table><thead><tr><th>Rank</th><th>Test Name</th><th>Test Suite</th><th>Action Priority</th><th>Value Score</th><th>Execution Rationale</th></tr></thead><tbody>{prio_rows}</tbody></table></div>' if prio_rows else ''}
            {f'<div class="section"><h2>Model Governance &amp; Calibration Audit</h2><table><thead><tr><th>Model ID &amp; Version</th><th>Model Type</th><th>Precision / Recall</th><th>F1 Score</th><th>Drift Status</th><th>Model Status</th></tr></thead><tbody>{model_rows}</tbody></table></div>' if model_rows else ''}
            """

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IBM BOB — Phase {d.phase_number:02d} Report ({html.escape(d.phase_name)})</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: #0B0F19;
            color: #F3F4F6;
            margin: 0;
            padding: 30px;
            line-height: 1.5;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: #111827;
            border: 1px solid #1F2937;
            border-radius: 12px;
            padding: 32px;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);
        }}
        .header {{
            border-bottom: 1px solid #1F2937;
            padding-bottom: 20px;
            margin-bottom: 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .title-area h1 {{
            margin: 0;
            font-size: 24px;
            color: #38BDF8;
        }}
        .title-area p {{
            margin: 4px 0 0 0;
            color: #9CA3AF;
            font-size: 14px;
        }}
        .status-badge {{
            background: {status_color};
            color: #000;
            font-weight: bold;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 14px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 32px;
        }}
        .metric-card {{
            background: #1F2937;
            border-radius: 8px;
            padding: 16px;
            text-align: center;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #34D399;
        }}
        .metric-label {{
            font-size: 12px;
            color: #9CA3AF;
            margin-top: 4px;
            text-transform: uppercase;
        }}
        .section {{
            margin-bottom: 32px;
        }}
        .section h2 {{
            font-size: 18px;
            color: #F9FAFB;
            border-bottom: 2px solid #374151;
            padding-bottom: 8px;
            margin-bottom: 16px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
            font-size: 14px;
        }}
        th {{
            background: #1F2937;
            padding: 10px;
            color: #9CA3AF;
            font-weight: 600;
        }}
        ul {{
            padding-left: 20px;
        }}
        li {{
            margin-bottom: 6px;
        }}
        .footer {{
            border-top: 1px solid #1F2937;
            padding-top: 16px;
            margin-top: 32px;
            font-size: 12px;
            color: #6B7280;
            display: flex;
            justify-content: space-between;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="title-area">
                <h1>IBM BOB — Phase {d.phase_number:02d}: {html.escape(d.phase_name)}</h1>
                <p>Generated on {d.generated_at} | Report ID: {d.report_id}</p>
            </div>
            <div class="status-badge">{d.status}</div>
        </div>

        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{overall_pct}%</div>
                <div class="metric-label">Overall Completion</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{d.completion.implementation}%</div>
                <div class="metric-label">Implementation</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{d.completion.testing}%</div>
                <div class="metric-label">Testing Pass Rate</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{d.testing.total_tests}</div>
                <div class="metric-label">Tests Passed</div>
            </div>
        </div>

        <div class="section">
            <h2>Executive Summary</h2>
            <p>{html.escape(d.executive_summary)}</p>
        </div>

        {phase_custom_html}

        <div class="section">
            <h2>What Has Been Done</h2>
            <ul>{done_list}</ul>
        </div>

        {f'<div class="section"><h2>Analysis Warnings</h2><ul>{warnings_list}</ul></div>' if warnings_list else ''}

        <div class="section">
            <h2>Remaining Work & Limitations</h2>
            <h3>Remaining Work</h3>
            <ul>{remaining_list}</ul>
            <h3>Known Limitations</h3>
            <ul>{limitations_list}</ul>
        </div>

        <div class="section">
            <h2>Capabilities Status</h2>
            <table>
                <thead>
                    <tr>
                        <th>Capability</th>
                        <th>Status</th>
                        <th>Required</th>
                        <th>Evidence</th>
                        <th>Tests</th>
                    </tr>
                </thead>
                <tbody>
                    {caps_rows}
                </tbody>
            </table>
        </div>

        <div class="section">
            <h2>API Implementation</h2>
            <table>
                <thead>
                    <tr>
                        <th>Method</th>
                        <th>Path</th>
                        <th>Purpose</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    {api_rows}
                </tbody>
            </table>
        </div>

        <div class="section">
            <h2>Generated Artifacts</h2>
            <table>
                <thead>
                    <tr>
                        <th>Artifact Name</th>
                        <th>Type</th>
                        <th>SHA-256 Checksum</th>
                        <th>Size</th>
                    </tr>
                </thead>
                <tbody>
                    {artifact_rows}
                </tbody>
            </table>
        </div>

        <div class="footer">
            <div>Platform: IBM BOB AI Software Logic Intelligence Engine</div>
            <div>Confidence: {d.evidence_confidence} | Revision: {d.source_revision}</div>
        </div>
    </div>
</body>
</html>"""
