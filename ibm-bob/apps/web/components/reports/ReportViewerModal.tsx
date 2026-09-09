'use client';

import { useState, useMemo } from 'react';
import { X, Download, Copy, Check, Search, FileText, Sparkles, ExternalLink, Eye } from 'lucide-react';
import { reportsApi } from '@/lib/api';

interface Props {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  reportContent: string;
  downloadUrl?: string;
  filenameStem?: string;
}

export default function ReportViewerModal({
  isOpen,
  onClose,
  title,
  reportContent,
  downloadUrl,
  filenameStem = 'ibm-bob-report',
}: Props) {
  const [copied, setCopied] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [viewMode, setViewMode] = useState<'preview' | 'raw'>('preview');

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(reportContent);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy content:', err);
    }
  };

  /**
   * Build a proper download URL, replacing the format param if already present
   * to avoid duplicate/conflicting format query params.
   */
  const _buildFormatUrl = (baseUrl: string, format: string): string => {
    if (baseUrl.includes('format=')) {
      return baseUrl.replace(/format=[^&]+/, `format=${format}`);
    }
    return baseUrl + (baseUrl.includes('?') ? '&' : '?') + `format=${format}`;
  };

  const handleDownload = (format: 'md' | 'html') => {
    if (downloadUrl) {
      const url = _buildFormatUrl(downloadUrl, format);
      reportsApi.downloadFile(url, `${filenameStem}.${format}`);
    } else {
      // Fallback: create blob from in-memory content
      const mimeType = format === 'html' ? 'text/html' : 'text/markdown';
      let content = reportContent;
      // For HTML format, wrap raw markdown in a styled HTML page
      if (format === 'html') {
        content = _wrapMarkdownAsHtml(reportContent, title);
      }
      const blob = new Blob([content], { type: mimeType });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${filenameStem}.${format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 3000);
    }
  };

  /**
   * Open the report in a new browser tab as HTML so it's immediately viewable.
   */
  const handleOpenInBrowser = () => {
    if (downloadUrl) {
      reportsApi.openReportInNewTab(downloadUrl);
    } else {
      // Build from local content
      const html = _wrapMarkdownAsHtml(reportContent, title);
      const blob = new Blob([html], { type: 'text/html' });
      const url = URL.createObjectURL(blob);
      window.open(url, '_blank');
      setTimeout(() => URL.revokeObjectURL(url), 30000);
    }
  };

  const filteredLines = useMemo(() => {
    if (!searchQuery.trim()) return null;
    const q = searchQuery.toLowerCase();
    return reportContent.split('\n').map((line, idx) => ({
      lineNumber: idx + 1,
      text: line,
      isMatch: line.toLowerCase().includes(q),
    }));
  }, [reportContent, searchQuery]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-4xl max-h-[90vh] flex flex-col bg-gray-950 border border-gray-800 rounded-3xl shadow-2xl overflow-hidden text-gray-100 ring-1 ring-white/10">
        
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-800 bg-gray-900/60 backdrop-blur-xl">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
              <FileText className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-lg font-bold text-white tracking-tight">{title}</h2>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800/60 font-semibold">
                  REPORT VIEWER
                </span>
              </div>
              <p className="text-xs text-gray-400">IBM BOB AI Logic Intelligence Engine</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {/* View Mode Toggle */}
            <div className="flex items-center bg-gray-900 border border-gray-800 rounded-xl p-1 text-xs">
              <button
                onClick={() => setViewMode('preview')}
                className={`px-3 py-1 rounded-lg font-semibold transition-all ${
                  viewMode === 'preview'
                    ? 'bg-cyan-600 text-white shadow-md'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                Preview
              </button>
              <button
                onClick={() => setViewMode('raw')}
                className={`px-3 py-1 rounded-lg font-semibold transition-all ${
                  viewMode === 'raw'
                    ? 'bg-cyan-600 text-white shadow-md'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                Raw Text
              </button>
            </div>

            <button
              onClick={onClose}
              className="p-2 rounded-xl text-gray-400 hover:text-white hover:bg-gray-800 transition-colors"
              title="Close modal"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Toolbar (Search & Actions) */}
        <div className="flex flex-wrap items-center justify-between gap-3 px-6 py-3 border-b border-gray-800/80 bg-gray-900/30">
          {/* Search bar */}
          <div className="relative flex-1 max-w-sm">
            <Search className="absolute left-3 top-2.5 w-4 h-4 text-gray-500" />
            <input
              type="text"
              placeholder="Search inside report..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-4 py-1.5 rounded-xl bg-gray-900 border border-gray-800 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500 transition-colors"
            />
            {searchQuery && (
              <button
                onClick={() => setSearchQuery('')}
                className="absolute right-3 top-2.5 text-xs text-gray-500 hover:text-white"
              >
                Clear
              </button>
            )}
          </div>

          {/* Action buttons */}
          <div className="flex items-center gap-2">
            <button
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-gray-900 hover:bg-gray-800 text-gray-200 border border-gray-800 transition-colors"
              title="Copy report text to clipboard"
            >
              {copied ? (
                <>
                  <Check className="w-3.5 h-3.5 text-emerald-400" />
                  <span className="text-emerald-400">Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="w-3.5 h-3.5 text-gray-400" />
                  <span>Copy Text</span>
                </>
              )}
            </button>

            <button
              onClick={handleOpenInBrowser}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-950/60 hover:bg-emerald-900/80 text-emerald-200 border border-emerald-800/50 transition-colors"
              title="Open report in a new browser tab for viewing"
            >
              <Eye className="w-3.5 h-3.5 text-emerald-400" />
              <span>Open in Browser</span>
            </button>

            <button
              onClick={() => handleDownload('html')}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-cyan-950/60 hover:bg-cyan-900/80 text-cyan-200 border border-cyan-800/50 transition-colors"
              title="Download formatted HTML file (viewable in any browser)"
            >
              <Download className="w-3.5 h-3.5 text-cyan-400" />
              <span>Download .HTML</span>
            </button>

            <button
              onClick={() => handleDownload('md')}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-purple-950/60 hover:bg-purple-900/80 text-purple-200 border border-purple-800/50 transition-colors"
              title="Download as Markdown file"
            >
              <Download className="w-3.5 h-3.5 text-purple-400" />
              <span>Download .MD</span>
            </button>
          </div>
        </div>

        {/* Content Viewer Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4 font-sans text-sm leading-relaxed">
          {filteredLines ? (
            <div className="space-y-1 font-mono text-xs">
              {filteredLines.map((item) => (
                <div
                  key={item.lineNumber}
                  className={`flex items-start gap-4 px-3 py-1 rounded-lg ${
                    item.isMatch
                      ? 'bg-yellow-500/20 text-yellow-200 border border-yellow-500/40'
                      : 'text-gray-400 opacity-60'
                  }`}
                >
                  <span className="w-8 text-right text-gray-600 select-none flex-shrink-0">
                    {item.lineNumber}
                  </span>
                  <pre className="whitespace-pre-wrap break-all flex-1">{item.text}</pre>
                </div>
              ))}
            </div>
          ) : viewMode === 'raw' ? (
            <pre className="p-4 rounded-2xl bg-gray-900 border border-gray-800/80 font-mono text-xs text-gray-300 whitespace-pre-wrap break-all leading-relaxed overflow-x-auto">
              {reportContent}
            </pre>
          ) : (
            <div className="prose prose-invert max-w-none space-y-4">
              {reportContent.split('\n').map((line, idx) => {
                if (line.startsWith('# ')) {
                  return (
                    <h1
                      key={idx}
                      className="text-xl font-extrabold text-cyan-400 border-b border-gray-800 pb-2 mt-4"
                    >
                      {line.replace('# ', '')}
                    </h1>
                  );
                }
                if (line.startsWith('## ')) {
                  return (
                    <h2 key={idx} className="text-lg font-bold text-white mt-6 border-b border-gray-800/50 pb-1">
                      {line.replace('## ', '')}
                    </h2>
                  );
                }
                if (line.startsWith('### ')) {
                  return (
                    <h3 key={idx} className="text-sm font-semibold text-cyan-300 mt-4">
                      {line.replace('### ', '')}
                    </h3>
                  );
                }
                if (line.startsWith('- ')) {
                  return (
                    <div key={idx} className="flex items-start gap-2 pl-4 text-xs text-gray-300">
                      <span className="text-cyan-400 mt-1">•</span>
                      <span>{line.replace('- ', '')}</span>
                    </div>
                  );
                }
                if (line.startsWith('> ')) {
                  return (
                    <blockquote
                      key={idx}
                      className="pl-4 py-1.5 border-l-4 border-cyan-500 bg-cyan-950/30 text-cyan-200 text-xs rounded-r-lg"
                    >
                      {line.replace('> ', '')}
                    </blockquote>
                  );
                }
                if (line.trim() === '---') {
                  return <hr key={idx} className="border-gray-800 my-4" />;
                }
                if (!line.trim()) return <div key={idx} className="h-2" />;

                return (
                  <p key={idx} className="text-xs text-gray-300 leading-relaxed">
                    {line}
                  </p>
                );
              })}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3 border-t border-gray-800 bg-gray-900/60 backdrop-blur-xl flex items-center justify-between text-xs text-gray-500">
          <div className="flex items-center gap-2">
            <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
            <span>Deterministic Static Analysis Facts — IBM BOB Engine</span>
          </div>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-xl font-semibold bg-gray-800 hover:bg-gray-700 text-white transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

/**
 * Wraps raw markdown text in a styled HTML document for direct browser viewing.
 */
function _wrapMarkdownAsHtml(md: string, title: string): string {
  const lines = md.split('\n');
  const bodyParts: string[] = [];

  for (const line of lines) {
    if (line.startsWith('# ')) {
      bodyParts.push(`<h1 style="color:#38bdf8;font-size:24px;border-bottom:2px solid #334155;padding-bottom:8px;margin-top:24px;">${_escapeHtml(line.slice(2))}</h1>`);
    } else if (line.startsWith('## ')) {
      bodyParts.push(`<h2 style="color:#f8fafc;font-size:18px;border-bottom:1px solid #334155;padding-bottom:6px;margin-top:20px;">${_escapeHtml(line.slice(3))}</h2>`);
    } else if (line.startsWith('### ')) {
      bodyParts.push(`<h3 style="color:#cbd5e1;font-size:15px;margin-top:16px;">${_escapeHtml(line.slice(4))}</h3>`);
    } else if (line.startsWith('- ')) {
      bodyParts.push(`<li style="color:#e2e8f0;margin-bottom:4px;">${_escapeHtml(line.slice(2))}</li>`);
    } else if (line.startsWith('> ')) {
      bodyParts.push(`<blockquote style="border-left:4px solid #0284c7;padding-left:12px;color:#94a3b8;margin:12px 0;">${_escapeHtml(line.slice(2))}</blockquote>`);
    } else if (line.trim() === '---') {
      bodyParts.push(`<hr style="border:none;border-top:1px solid #334155;margin:20px 0;" />`);
    } else if (line.trim()) {
      bodyParts.push(`<p style="color:#e2e8f0;margin:8px 0;line-height:1.6;">${_escapeHtml(line)}</p>`);
    }
  }

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>${_escapeHtml(title)}</title>
  <style>
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: #0f172a;
      color: #f8fafc;
      padding: 40px;
      max-width: 900px;
      margin: 0 auto;
    }
    .report-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid #1e293b;
      padding-bottom: 16px;
      margin-bottom: 24px;
    }
    .logo { font-size: 20px; font-weight: 800; color: #38bdf8; }
    @media print {
      body { background: #ffffff; color: #000000; padding: 20px; }
      h1, h2, h3 { color: #000000 !important; }
    }
  </style>
</head>
<body>
  <div class="report-header">
    <div class="logo">IBM BOB — Intelligence Report</div>
  </div>
  ${bodyParts.join('\n')}
</body>
</html>`;
}

function _escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
