'use client';

import { Download } from 'lucide-react';

export interface ScanReportData {
  id: string;
  status: string;
  progress: number;
  current_stage?: string;
  started_at?: string;
  created_at?: string;
  error_message?: string;
}

export interface ManifestReportData {
  total_files: number;
  source_files: number;
  test_files: number;
  configuration_files: number;
  total_lines: number;
  total_bytes: number;
  binary_files: number;
  ignored_files: number;
  scan_duration_seconds?: number;
  languages?: Array<{
    language: string;
    file_count: number;
    line_count: number;
    computedPct: number;
    color: string;
  }>;
}

export interface ASTSummaryData {
  parsed_files_count: number;
  failed_files_count: number;
  ast_nodes_count: number;
  functions_count: number;
  classes_count: number;
  imports_count: number;
  parse_duration_seconds?: number;
}

export interface ResolutionSummaryData {
  scan_id: string;
  total_symbols: number;
  total_references: number;
  resolved_references: number;
  unresolved_references: number;
  external_references: number;
  resolution_rate_percentage: number;
}

export interface SymbolReportItem {
  name: string;
  symbol_kind: string;
  qualified_name: string;
  language: string;
}

export interface DependencyReportItem {
  source_module_id: string;
  dependency_type: string;
  imported_symbol?: string | null;
  resolution_status: string;
}

export interface CallGraphSummaryData {
  total_call_sites: number;
  total_call_edges: number;
  resolved_calls: number;
  unresolved_calls: number;
  ambiguous_calls: number;
  dynamic_calls: number;
  external_calls: number;
  resolution_rate_percentage: number;
}

export interface CFGSummaryData {
  total_cfgs: number;
  total_basic_blocks: number;
  total_edges: number;
  total_branches: number;
  total_loops: number;
  average_cyclomatic_complexity: number;
  max_cyclomatic_complexity: number;
}

export interface DataFlowSummaryData {
  scan_id: string;
  total_definitions: number;
  total_uses: number;
  total_def_use_edges: number;
  total_use_def_edges: number;
  reaching_definition_count: number;
  live_variable_count: number;
  dead_definition_count: number;
  dead_store_count: number;
  uninitialized_use_count: number;
  parameter_flow_count: number;
  return_flow_count: number;
  field_flow_count: number;
  closure_flow_count: number;
  data_flow_complexity_index: number;
}

interface Props {
  scan: ScanReportData;
  manifest: ManifestReportData;
  astSummary?: ASTSummaryData | null;
  resolutionSummary?: ResolutionSummaryData | null;
  callGraphSummary?: CallGraphSummaryData | null;
  cfgSummary?: CFGSummaryData | null;
  dataFlowSummary?: DataFlowSummaryData | null;
  symbols?: SymbolReportItem[];
  dependencies?: DependencyReportItem[];
}

function fmtNumber(n: number) {
  return new Intl.NumberFormat().format(n);
}
function fmtBytes(bytes: number) {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
}
function fmtDuration(s?: number) {
  if (s == null) return '—';
  if (s < 60) return `${s.toFixed(1)}s`;
  return `${Math.floor(s / 60)}m ${Math.round(s % 60)}s`;
}

function buildReportHtml(
  scan: ScanReportData,
  manifest: ManifestReportData,
  astSummary?: ASTSummaryData | null,
  resolutionSummary?: ResolutionSummaryData | null,
  callGraphSummary?: CallGraphSummaryData | null,
  cfgSummary?: CFGSummaryData | null,
  dataFlowSummary?: DataFlowSummaryData | null,
  symbols?: SymbolReportItem[],
  dependencies?: DependencyReportItem[]
): string {
  const now = new Date().toLocaleString('en-GB', {
    year: 'numeric', month: 'long', day: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
  const startedAt = scan.started_at
    ? new Date(scan.started_at).toLocaleString('en-GB', {
        year: 'numeric', month: 'long', day: 'numeric',
        hour: '2-digit', minute: '2-digit',
      })
    : '—';

  const langs = manifest.languages ?? [];
  const totalLangLines = langs.reduce((s, l) => s + l.line_count, 0);

  const barSegments = langs
    .map(
      (l) =>
        `<div style="display:inline-block;height:100%;width:${Math.max(l.computedPct, 0.5)}%;background:${l.color};vertical-align:top;"></div>`
    )
    .join('');

  const langRows = langs
    .map(
      (l, i) =>
        `<tr style="background:${i % 2 === 0 ? '#f9fafb' : '#ffffff'}">
          <td style="padding:8px 14px;border:1px solid #e5e7eb;vertical-align:middle">
            <div style="display:flex;align-items:center;gap:8px">
              <span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:${l.color};flex-shrink:0"></span>
              <span style="font-weight:600;color:#111827">${l.language}</span>
            </div>
          </td>
          <td style="padding:8px 14px;text-align:right;border:1px solid #e5e7eb;font-family:monospace;color:#374151">${fmtNumber(l.file_count)}</td>
          <td style="padding:8px 14px;text-align:right;border:1px solid #e5e7eb;font-family:monospace;color:#374151">${fmtNumber(l.line_count)}</td>
          <td style="padding:8px 14px;text-align:right;border:1px solid #e5e7eb;font-family:monospace;font-weight:700;color:${l.color}">${l.computedPct.toFixed(1)}%</td>
        </tr>`
    )
    .join('');

  const symbolRows = (symbols ?? []).slice(0, 15).map((s, i) => `
    <tr style="background:${i % 2 === 0 ? '#f9fafb' : '#ffffff'}">
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-family:monospace;font-weight:600;color:#111827">${s.name}</td>
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-size:11px"><span style="background:#e0e7ff;color:#3730a3;padding:2px 8px;border-radius:12px;font-weight:600">${s.symbol_kind}</span></td>
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-family:monospace;font-size:11px;color:#4b5563">${s.qualified_name}</td>
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-size:11px;text-transform:uppercase">${s.language}</td>
    </tr>
  `).join('');

  const depRows = (dependencies ?? []).slice(0, 15).map((d, i) => `
    <tr style="background:${i % 2 === 0 ? '#f9fafb' : '#ffffff'}">
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-family:monospace;color:#4f46e5">${d.source_module_id}</td>
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-size:11px;text-transform:uppercase;color:#6b7280">${d.dependency_type}</td>
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-family:monospace;color:#111827">${d.imported_symbol || 'External'}</td>
      <td style="padding:8px 14px;border:1px solid #e5e7eb;font-size:11px"><span style="background:#f3e8ff;color:#6b21a8;padding:2px 8px;border-radius:12px;font-weight:600">${d.resolution_status}</span></td>
    </tr>
  `).join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>IBM BOB Comprehensive Phase 6 Report — ${scan.id.substring(0, 8)}</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', Arial, sans-serif; color: #111827; background: #fff; font-size: 13px; line-height: 1.6; }
    .cover { background: linear-gradient(135deg, #0f172a 0%, #0e7490 50%, #1e1b4b 100%); color: #fff; padding: 48px 48px 36px; }
    .cover-logo { display: flex; align-items: center; gap: 14px; margin-bottom: 24px; }
    .cover-logo-icon { width: 48px; height: 48px; background: rgba(255,255,255,0.15); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
    .cover-title { font-size: 32px; font-weight: 800; letter-spacing: -1px; margin-bottom: 6px; }
    .cover-sub { font-size: 14px; opacity: 0.85; margin-bottom: 24px; }
    .cover-meta { display: flex; flex-wrap: wrap; gap: 10px; }
    .cover-chip { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2); border-radius: 20px; padding: 4px 14px; font-size: 12px; font-family: monospace; }
    .status-badge { display: inline-block; background: #10b981; color: #fff; border-radius: 20px; padding: 3px 12px; font-size: 11px; font-weight: 700; text-transform: uppercase; margin-left: 8px; }
    .content { padding: 40px 48px; }
    .section-header { display: flex; align-items: center; gap: 10px; font-size: 16px; font-weight: 700; color: #1e1b4b; margin-top: 24px; margin-bottom: 16px; padding-bottom: 8px; border-bottom: 2px solid #e0e7ff; }
    .cards-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 24px; }
    .card { border: 1px solid #e0e7ff; border-radius: 12px; padding: 14px 16px; background: linear-gradient(135deg, #fafafa, #f0fdf4); }
    .card-label { font-size: 10px; font-weight: 600; color: #6b7280; text-transform: uppercase; margin-bottom: 6px; }
    .card-value { font-size: 22px; font-weight: 800; color: #111827; }
    table { width: 100%; border-collapse: collapse; font-size: 12px; margin-bottom: 24px; }
    th { padding: 10px 14px; text-align: left; background: linear-gradient(135deg, #0e7490, #1e1b4b); color: #fff; font-weight: 600; font-size: 11px; text-transform: uppercase; }
    .lang-bar { height: 12px; border-radius: 6px; overflow: hidden; background: #e5e7eb; margin-bottom: 16px; }
    .footer { margin-top: 48px; padding-top: 16px; border-top: 1px solid #e5e7eb; font-size: 11px; color: #9ca3af; display: flex; justify-content: space-between; }
  </style>
</head>
<body>

<div class="cover">
  <div class="cover-logo">
    <div class="cover-logo-icon">⚡</div>
    <div>
      <div style="font-size: 22px; font-weight: 800;">IBM BOB</div>
      <div style="font-size: 12px; opacity: 0.85;">Software Logic Intelligence Platform</div>
    </div>
  </div>
  <div class="cover-title">
    Phase 6 Master Scan Analysis Report
    <span class="status-badge">${scan.status}</span>
  </div>
  <div class="cover-sub">Comprehensive Code Intelligence: Repository, AST, Symbols, Call Graph, CFG & Data Flow Analysis</div>
  <div class="cover-meta">
    <span class="cover-chip"><strong>Scan ID:</strong> ${scan.id}</span>
    <span class="cover-chip"><strong>Generated:</strong> ${now}</span>
    <span class="cover-chip"><strong>Duration:</strong> ${fmtDuration(manifest.scan_duration_seconds)}</span>
  </div>
</div>

<div class="content">

  <!-- PHASE 6 DATA FLOW SUMMARY -->
  ${dataFlowSummary ? `
    <div class="section-header">
      <span>🔀</span> Phase 6: Data Flow Intelligence Summary
    </div>
    <div class="cards-grid">
      <div class="card">
        <div class="card-label">Total Definitions</div>
        <div class="card-value">${fmtNumber(dataFlowSummary.total_definitions)}</div>
      </div>
      <div class="card">
        <div class="card-label">Total Uses</div>
        <div class="card-value">${fmtNumber(dataFlowSummary.total_uses)}</div>
      </div>
      <div class="card">
        <div class="card-label">Def-Use Chains</div>
        <div class="card-value" style="color:#0891b2">${fmtNumber(dataFlowSummary.total_def_use_edges)}</div>
      </div>
      <div class="card">
        <div class="card-label">Diagnostics & Risks</div>
        <div class="card-value" style="color:#d97706">${dataFlowSummary.uninitialized_use_count + dataFlowSummary.dead_store_count}</div>
      </div>
    </div>
  ` : ''}

  <!-- PHASE 5 CFG SUMMARY -->
  ${cfgSummary ? `
    <div class="section-header">
      <span>🌿</span> Phase 5: Control Flow Intelligence Summary
    </div>
    <div class="cards-grid">
      <div class="card">
        <div class="card-label">Total CFGs</div>
        <div class="card-value">${fmtNumber(cfgSummary.total_cfgs)}</div>
      </div>
      <div class="card">
        <div class="card-label">Basic Blocks</div>
        <div class="card-value">${fmtNumber(cfgSummary.total_basic_blocks)}</div>
      </div>
      <div class="card">
        <div class="card-label">Edges & Branches</div>
        <div class="card-value" style="color:#4f46e5">${fmtNumber(cfgSummary.total_edges)}</div>
      </div>
      <div class="card">
        <div class="card-label">Avg Cyclomatic Comp.</div>
        <div class="card-value" style="color:#10b981">${cfgSummary.average_cyclomatic_complexity.toFixed(1)}</div>
      </div>
    </div>
  ` : ''}

  <!-- PHASE 4 CALL GRAPH SUMMARY -->
  ${callGraphSummary ? `
    <div class="section-header">
      <span>⚡</span> Phase 4: Call Graph Intelligence Summary
    </div>
    <div class="cards-grid">
      <div class="card">
        <div class="card-label">Total Call Sites</div>
        <div class="card-value">${fmtNumber(callGraphSummary.total_call_sites)}</div>
      </div>
      <div class="card">
        <div class="card-label">Total Call Edges</div>
        <div class="card-value">${fmtNumber(callGraphSummary.total_call_edges)}</div>
      </div>
      <div class="card">
        <div class="card-label">Resolution Rate</div>
        <div class="card-value" style="color:#10b981">${callGraphSummary.resolution_rate_percentage.toFixed(1)}%</div>
      </div>
      <div class="card">
        <div class="card-label">Unresolved / External</div>
        <div class="card-value" style="color:#d97706">${callGraphSummary.unresolved_calls} / ${callGraphSummary.external_calls}</div>
      </div>
    </div>
  ` : ''}

  <!-- PHASE 3 SUMMARY -->
  ${resolutionSummary ? `
    <div class="section-header">
      <span>🔗</span> Phase 3: Symbol & Dependency Intelligence Summary
    </div>
    <div class="cards-grid">
      <div class="card">
        <div class="card-label">Total Symbols</div>
        <div class="card-value">${fmtNumber(resolutionSummary.total_symbols)}</div>
      </div>
      <div class="card">
        <div class="card-label">Total References</div>
        <div class="card-value">${fmtNumber(resolutionSummary.total_references)}</div>
      </div>
      <div class="card">
        <div class="card-label">Resolution Rate</div>
        <div class="card-value" style="color:#10b981">${resolutionSummary.resolution_rate_percentage.toFixed(1)}%</div>
      </div>
      <div class="card">
        <div class="card-label">Unresolved / External</div>
        <div class="card-value" style="color:#d97706">${resolutionSummary.unresolved_references} / ${resolutionSummary.external_references}</div>
      </div>
    </div>
  ` : ''}

  <!-- SYMBOLS TABLE SAMPLE -->
  ${(symbols ?? []).length > 0 ? `
    <div class="section-header">
      <span>📦</span> Indexed Program Symbols (Sample)
    </div>
    <table>
      <thead>
        <tr>
          <th>Symbol Name</th>
          <th>Kind</th>
          <th>Fully Qualified Name</th>
          <th>Language</th>
        </tr>
      </thead>
      <tbody>${symbolRows}</tbody>
    </table>
  ` : ''}

  <!-- DEPENDENCIES TABLE SAMPLE -->
  ${(dependencies ?? []).length > 0 ? `
    <div class="section-header">
      <span>🌐</span> Module Dependency Graph (Sample)
    </div>
    <table>
      <thead>
        <tr>
          <th>Source Module</th>
          <th>Dependency Type</th>
          <th>Target Module / Symbol</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>${depRows}</tbody>
    </table>
  ` : ''}

  <!-- PHASE 2 AST SUMMARY -->
  ${astSummary ? `
    <div class="section-header">
      <span>🌲</span> Phase 2: AST Code Intelligence Summary
    </div>
    <div class="cards-grid">
      <div class="card">
        <div class="card-label">Parsed Files</div>
        <div class="card-value">${fmtNumber(astSummary.parsed_files_count)}</div>
      </div>
      <div class="card">
        <div class="card-label">AST Nodes</div>
        <div class="card-value">${fmtNumber(astSummary.ast_nodes_count)}</div>
      </div>
      <div class="card">
        <div class="card-label">Functions</div>
        <div class="card-value">${fmtNumber(astSummary.functions_count)}</div>
      </div>
      <div class="card">
        <div class="card-label">Classes / Structs</div>
        <div class="card-value">${fmtNumber(astSummary.classes_count)}</div>
      </div>
    </div>
  ` : ''}

  <!-- PHASE 1 REPOSITORY STATS -->
  <div class="section-header">
    <span>📊</span> Repository Statistics
  </div>
  <div class="cards-grid">
    <div class="card">
      <div class="card-label">Total Files</div>
      <div class="card-value">${fmtNumber(manifest.total_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Source Files</div>
      <div class="card-value">${fmtNumber(manifest.source_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Total Lines</div>
      <div class="card-value">${fmtNumber(manifest.total_lines)}</div>
    </div>
    <div class="card">
      <div class="card-label">Total Size</div>
      <div class="card-value">${fmtBytes(manifest.total_bytes)}</div>
    </div>
  </div>

  <!-- LANGUAGE DISTRIBUTION -->
  ${langs.length > 0 ? `
    <div class="section-header">
      <span>🗂</span> Language Distribution
    </div>
    <div class="lang-bar">${barSegments}</div>
    <table>
      <thead>
        <tr>
          <th>Language</th>
          <th style="text-align:right">Files</th>
          <th style="text-align:right">Lines</th>
          <th style="text-align:right">Share</th>
        </tr>
      </thead>
      <tbody>${langRows}</tbody>
    </table>
  ` : ''}

  <div class="footer">
    <span>IBM BOB — AI Software Logic Intelligence Platform</span>
    <span>Report generated ${now}</span>
  </div>
</div>

<script>
  function downloadHtml() {
    var blob = new Blob(['<!DOCTYPE html>' + document.documentElement.outerHTML], { type: 'text/html' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'ibm-bob-scan-${scan.id.substring(0, 8)}-report.html';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  }
  window.addEventListener('load', function() {
    setTimeout(function() { window.print(); }, 500);
  });
</script>
<style>
  @media print {
    .no-print { display: none !important; }
    body { padding-top: 0 !important; }
  }
</style>
<div class="no-print" style="position:fixed;top:0;left:0;right:0;background:#0f172a;color:#fff;padding:10px 24px;display:flex;align-items:center;justify-content:space-between;z-index:99999;box-shadow:0 4px 12px rgba(0,0,0,0.4);font-family:sans-serif;">
  <div style="font-weight:700;font-size:14px;display:flex;align-items:center;gap:8px;">
    <span>⚡ IBM BOB Master Scan Report</span>
    <span style="font-size:11px;opacity:0.7;font-family:monospace;">(${scan.id.substring(0, 8)})</span>
  </div>
  <div style="display:flex;gap:10px;">
    <button onclick="window.print()" style="background:linear-gradient(135deg, #4f46e5, #7c3aed);color:#fff;border:none;padding:7px 16px;border-radius:8px;font-weight:600;font-size:12px;cursor:pointer;box-shadow:0 2px 6px rgba(79,70,229,0.4);">
      🖨 Print / Save as PDF
    </button>
    <button onclick="downloadHtml()" style="background:linear-gradient(135deg, #0891b2, #2563eb);color:#fff;border:none;padding:7px 16px;border-radius:8px;font-weight:600;font-size:12px;cursor:pointer;box-shadow:0 2px 6px rgba(8,145,178,0.4);">
      💾 Save HTML Report
    </button>
  </div>
</div>
</body>
</html>`;
}

export default function DownloadReportButton({
  scan,
  manifest,
  astSummary,
  resolutionSummary,
  callGraphSummary,
  cfgSummary,
  dataFlowSummary,
  symbols,
  dependencies,
}: Props) {
  function handleDownload() {
    const html = buildReportHtml(
      scan,
      manifest,
      astSummary,
      resolutionSummary,
      callGraphSummary,
      cfgSummary,
      dataFlowSummary,
      symbols,
      dependencies
    );
    let win = window.open('', '_blank');
    if (!win) {
      const blob = new Blob([html], { type: 'text/html' });
      const blobUrl = URL.createObjectURL(blob);
      win = window.open(blobUrl, '_blank');
    }
    if (win && !win.closed) {
      win.document.open();
      win.document.write(html);
      win.document.close();
    }
  }

  return (
    <button
      id={`download-report-${scan.id}`}
      onClick={handleDownload}
      className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold
                 bg-gradient-to-r from-indigo-500 to-purple-600 text-white
                 hover:from-indigo-400 hover:to-purple-500
                 transition-all duration-200 shadow-lg shadow-purple-900/30
                 active:scale-95 focus:outline-none focus:ring-2 focus:ring-purple-500/60 cursor-pointer"
      title="Download Phase 6 Master Scan Report as PDF / HTML"
    >
      <Download className="w-4 h-4" />
      Download PDF Report
    </button>
  );
}
