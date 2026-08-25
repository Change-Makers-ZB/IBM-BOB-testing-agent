'use client';

import { Download } from 'lucide-react';

// Minimal serialisable types passed from the server component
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

interface Props {
  scan: ScanReportData;
  manifest: ManifestReportData;
}

/* ─── Formatting helpers (client-safe, no server imports) ─────────── */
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

/* ─── HTML report generator ──────────────────────────────────────── */
function buildReportHtml(scan: ScanReportData, manifest: ManifestReportData): string {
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

  /* ── Language bar segments ── */
  const barSegments = langs
    .map(
      (l) =>
        `<div style="display:inline-block;height:100%;width:${Math.max(l.computedPct, 0.5)}%;` +
        `background:${l.color};vertical-align:top;" title="${l.language} ${l.computedPct.toFixed(1)}%"></div>`,
    )
    .join('');

  /* ── Language table rows ── */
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
          <td style="padding:8px 14px;border:1px solid #e5e7eb;width:180px">
            <div style="height:8px;background:#e5e7eb;border-radius:4px;overflow:hidden">
              <div style="height:100%;width:${l.computedPct}%;background:${l.color};border-radius:4px"></div>
            </div>
          </td>
        </tr>`,
    )
    .join('');

  /* ── Stats rows ── */
  const statsRows = [
    ['Total Files',   fmtNumber(manifest.total_files)],
    ['Source Files',  fmtNumber(manifest.source_files)],
    ['Test Files',    fmtNumber(manifest.test_files)],
    ['Config Files',  fmtNumber(manifest.configuration_files)],
    ['Total Lines',   fmtNumber(manifest.total_lines)],
    ['Total Size',    fmtBytes(manifest.total_bytes)],
    ['Binary Files',  fmtNumber(manifest.binary_files)],
    ['Ignored Files', fmtNumber(manifest.ignored_files)],
  ]
    .map(
      ([k, v], i) =>
        `<tr style="background:${i % 2 === 0 ? '#f9fafb' : '#ffffff'}">
          <td style="padding:9px 14px;border:1px solid #e5e7eb;font-weight:600;color:#374151;width:50%">${k}</td>
          <td style="padding:9px 14px;border:1px solid #e5e7eb;font-family:monospace;color:#111827">${v}</td>
        </tr>`,
    )
    .join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>IBM BOB Scan Report — ${scan.id.substring(0, 8)}</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Segoe UI', Arial, sans-serif;
      color: #111827;
      background: #fff;
      font-size: 13px;
      line-height: 1.6;
    }

    /* ── Cover / header ── */
    .cover {
      background: linear-gradient(135deg, #1e1b4b 0%, #312e81 40%, #4c1d95 100%);
      color: #fff;
      padding: 48px 48px 36px;
      page-break-after: avoid;
    }
    .cover-logo {
      display: flex;
      align-items: center;
      gap: 14px;
      margin-bottom: 32px;
    }
    .cover-logo-icon {
      width: 52px; height: 52px;
      background: rgba(255,255,255,0.15);
      border-radius: 14px;
      display: flex; align-items: center; justify-content: center;
      font-size: 26px;
      border: 1px solid rgba(255,255,255,0.2);
    }
    .cover-logo-text { font-size: 22px; font-weight: 800; letter-spacing: -0.5px; }
    .cover-logo-sub  { font-size: 12px; opacity: 0.6; margin-top: 2px; }

    .cover-title  { font-size: 36px; font-weight: 800; letter-spacing: -1px; margin-bottom: 6px; }
    .cover-sub    { font-size: 14px; opacity: 0.7; margin-bottom: 28px; }

    .cover-meta {
      display: flex; flex-wrap: wrap; gap: 10px;
    }
    .cover-chip {
      background: rgba(255,255,255,0.12);
      border: 1px solid rgba(255,255,255,0.2);
      border-radius: 20px;
      padding: 5px 14px;
      font-size: 12px;
      font-family: monospace;
    }
    .cover-chip strong { font-weight: 700; opacity: 1; }

    .status-badge {
      display: inline-block;
      background: #10b981;
      color: #fff;
      border-radius: 20px;
      padding: 3px 12px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.5px;
      text-transform: uppercase;
      vertical-align: middle;
      margin-left: 8px;
    }

    /* ── Main content ── */
    .content { padding: 40px 48px; }

    /* ── Section headers ── */
    .section-header {
      display: flex; align-items: center; gap: 10px;
      font-size: 16px; font-weight: 700; color: #1e1b4b;
      margin-bottom: 16px; padding-bottom: 8px;
      border-bottom: 2px solid #e0e7ff;
    }
    .section-icon {
      width: 28px; height: 28px;
      background: linear-gradient(135deg, #6366f1, #8b5cf6);
      border-radius: 8px;
      display: flex; align-items: center; justify-content: center;
      color: #fff; font-size: 14px;
      flex-shrink: 0;
    }

    /* ── Summary cards (2-col grid) ── */
    .cards-grid {
      display: grid;
      grid-template-columns: 1fr 1fr 1fr 1fr;
      gap: 12px;
      margin-bottom: 36px;
    }
    .card {
      border: 1px solid #e0e7ff;
      border-radius: 12px;
      padding: 14px 16px;
      background: linear-gradient(135deg, #fafafa, #f5f3ff);
    }
    .card-label { font-size: 10px; font-weight: 600; color: #6b7280; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px; }
    .card-value { font-size: 22px; font-weight: 800; color: #111827; line-height: 1; }

    /* ── Tables ── */
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th {
      padding: 10px 14px; text-align: left;
      background: linear-gradient(135deg, #1e1b4b, #312e81);
      color: #fff; font-weight: 600; font-size: 11px;
      letter-spacing: 0.5px; text-transform: uppercase;
    }
    th:last-child { border-radius: 0 6px 0 0; }
    th:first-child { border-radius: 6px 0 0 0; }

    /* ── Language bar ── */
    .lang-bar {
      height: 14px;
      border-radius: 7px;
      overflow: hidden;
      background: #e5e7eb;
      margin-bottom: 18px;
      white-space: nowrap;
      font-size: 0;
    }

    /* ── Progress (scan) ── */
    .progress-wrap {
      background: #e0e7ff;
      border-radius: 6px;
      overflow: hidden;
      height: 10px;
      margin: 8px 0 24px;
    }
    .progress-bar {
      height: 100%;
      background: linear-gradient(90deg, #6366f1, #8b5cf6, #a855f7);
      border-radius: 6px;
    }

    /* ── Scan detail boxes ── */
    .detail-box {
      display: grid; grid-template-columns: 1fr 1fr;
      gap: 12px; margin-bottom: 36px;
    }
    .detail-item { padding: 12px 16px; background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 10px; }
    .detail-item .lbl { font-size: 10px; font-weight: 600; color: #6b7280; text-transform: uppercase; letter-spacing: 0.5px; }
    .detail-item .val { font-size: 14px; font-weight: 700; color: #111827; margin-top: 4px; font-family: monospace; }

    /* ── Footer ── */
    .footer {
      margin-top: 48px; padding-top: 16px;
      border-top: 1px solid #e5e7eb;
      font-size: 11px; color: #9ca3af;
      display: flex; justify-content: space-between;
    }

    @media print {
      body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      .cover { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      .section-icon { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      .progress-bar { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      th { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    }
  </style>
</head>
<body>

<!-- ═══════════════════════ COVER ═══════════════════════ -->
<div class="cover">
  <div class="cover-logo">
    <div class="cover-logo-icon">🤖</div>
    <div>
      <div class="cover-logo-text">IBM BOB</div>
      <div class="cover-logo-sub">Automated Code Analysis Platform</div>
    </div>
  </div>

  <div class="cover-title">
    Scan Report
    <span class="status-badge">${scan.status}</span>
  </div>
  <div class="cover-sub">Comprehensive repository analysis report generated by IBM BOB</div>

  <div class="cover-meta">
    <span class="cover-chip"><strong>Scan ID:</strong> ${scan.id}</span>
    <span class="cover-chip"><strong>Generated:</strong> ${now}</span>
    <span class="cover-chip"><strong>Started:</strong> ${startedAt}</span>
    ${manifest.scan_duration_seconds != null ? `<span class="cover-chip"><strong>Duration:</strong> ${fmtDuration(manifest.scan_duration_seconds)}</span>` : ''}
    ${scan.current_stage ? `<span class="cover-chip"><strong>Stage:</strong> ${scan.current_stage}</span>` : ''}
  </div>
</div>

<!-- ═══════════════════════ CONTENT ═══════════════════════ -->
<div class="content">

  <!-- Scan Progress -->
  <div class="section-header">
    <div class="section-icon">⚡</div>
    Scan Overview
  </div>
  <div class="detail-box">
    <div class="detail-item">
      <div class="lbl">Scan ID</div>
      <div class="val" style="font-size:11px">${scan.id}</div>
    </div>
    <div class="detail-item">
      <div class="lbl">Status</div>
      <div class="val">${scan.status.toUpperCase()}</div>
    </div>
    <div class="detail-item">
      <div class="lbl">Started At</div>
      <div class="val" style="font-size:12px">${startedAt}</div>
    </div>
    <div class="detail-item">
      <div class="lbl">Duration</div>
      <div class="val">${fmtDuration(manifest.scan_duration_seconds)}</div>
    </div>
  </div>

  <div style="margin-bottom:8px;font-size:12px;font-weight:600;color:#374151">
    Progress — ${scan.progress}%
  </div>
  <div class="progress-wrap">
    <div class="progress-bar" style="width:${scan.progress}%"></div>
  </div>

  <!-- Repository Statistics -->
  <div class="section-header">
    <div class="section-icon">📊</div>
    Repository Statistics
  </div>

  <!-- Big stat cards -->
  <div class="cards-grid" style="margin-bottom:20px">
    <div class="card">
      <div class="card-label">Total Files</div>
      <div class="card-value">${fmtNumber(manifest.total_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Source Files</div>
      <div class="card-value">${fmtNumber(manifest.source_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Test Files</div>
      <div class="card-value">${fmtNumber(manifest.test_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Config Files</div>
      <div class="card-value">${fmtNumber(manifest.configuration_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Total Lines</div>
      <div class="card-value">${fmtNumber(manifest.total_lines)}</div>
    </div>
    <div class="card">
      <div class="card-label">Total Size</div>
      <div class="card-value">${fmtBytes(manifest.total_bytes)}</div>
    </div>
    <div class="card">
      <div class="card-label">Binary Files</div>
      <div class="card-value">${fmtNumber(manifest.binary_files)}</div>
    </div>
    <div class="card">
      <div class="card-label">Ignored Files</div>
      <div class="card-value">${fmtNumber(manifest.ignored_files)}</div>
    </div>
  </div>

  <!-- Detail table -->
  <table style="margin-bottom:40px">
    <thead>
      <tr>
        <th>Metric</th>
        <th>Value</th>
      </tr>
    </thead>
    <tbody>${statsRows}</tbody>
  </table>

  ${
    langs.length > 0
      ? `<!-- Language Distribution -->
  <div class="section-header">
    <div class="section-icon">🗂</div>
    Language Distribution
    <span style="margin-left:auto;font-size:12px;font-weight:400;color:#6b7280;font-family:monospace">
      ${fmtNumber(totalLangLines)} total lines
    </span>
  </div>

  <!-- Stacked bar -->
  <div class="lang-bar">${barSegments}</div>

  <!-- Language table -->
  <table>
    <thead>
      <tr>
        <th>Language</th>
        <th style="text-align:right">Files</th>
        <th style="text-align:right">Lines</th>
        <th style="text-align:right">Share</th>
        <th>Distribution</th>
      </tr>
    </thead>
    <tbody>${langRows}</tbody>
  </table>`
      : ''
  }

  <!-- Footer -->
  <div class="footer">
    <span>IBM BOB — Automated Code Analysis Platform</span>
    <span>Report generated ${now}</span>
  </div>
</div>

<script>
  // Auto-open print dialog after page loads
  window.addEventListener('load', function() {
    setTimeout(function() { window.print(); }, 300);
  });
</script>
</body>
</html>`;
}

/* ─── Component ─────────────────────────────────────────────────── */
export default function DownloadReportButton({ scan, manifest }: Props) {
  function handleDownload() {
    const html = buildReportHtml(scan, manifest);
    const win = window.open('', '_blank');
    if (!win) {
      alert('Pop-up blocked! Please allow pop-ups for this site, then try again.');
      return;
    }
    win.document.open();
    win.document.write(html);
    win.document.close();
  }

  return (
    <button
      id={`download-report-${scan.id}`}
      onClick={handleDownload}
      className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold
                 bg-gradient-to-r from-indigo-500 to-purple-600 text-white
                 hover:from-indigo-400 hover:to-purple-500
                 transition-all duration-200 shadow-lg shadow-purple-900/30
                 active:scale-95 focus:outline-none focus:ring-2 focus:ring-purple-500/60"
      title="Download scan report as PDF"
    >
      <Download className="w-4 h-4" />
      Download PDF
    </button>
  );
}
