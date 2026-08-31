'use client';

import React from 'react';
import { Box, Link2, Target, AlertTriangle, ShieldCheck, Download } from 'lucide-react';
import { reportsApi } from '@/lib/api';

interface SummaryData {
  total_symbols: number;
  total_references: number;
  resolved_references: number;
  unresolved_references: number;
  external_references: number;
  resolution_rate_percentage: number;
}

export const ResolutionSummaryPanel: React.FC<{ summary: SummaryData | null }> = ({ summary }) => {
  if (!summary) return null;

  const rate = summary.resolution_rate_percentage;

  const handleDownload = () => {
    reportsApi.downloadFile(reportsApi.getPhase3ReportUrl(), 'phase-3-report.md');
  };

  return (
    <div className="space-y-4 mb-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <p className="text-xs text-slate-400">
            Lexical scope tree indexing, cross-module symbol resolution, reference binding, and dependency graph
          </p>
        </div>
        <div className="flex items-center gap-2.5 flex-shrink-0">
          <button
            onClick={handleDownload}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-purple-900/40 transition-all duration-200 active:scale-95 cursor-pointer"
            title="Download Phase 3 Executive & Architectural Report (.md)"
          >
            <Download className="w-3.5 h-3.5" />
            Download Phase 3 Report (.md)
          </button>
          <span className="px-3 py-1 bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 rounded-full text-xs font-semibold">
            Symbol Intelligence
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Box className="w-4 h-4 text-purple-400" />
            Total Symbols
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.total_symbols.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">Indexed in scopes</div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Link2 className="w-4 h-4 text-indigo-400" />
            References
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.total_references.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">Usage sites</div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            Resolved
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.resolved_references.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">Exact scope bound</div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <AlertTriangle className="w-4 h-4 text-rose-400" />
            Unresolved
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.unresolved_references.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">Dynamic / Missing</div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Target className="w-4 h-4 text-cyan-400" />
            External
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.external_references.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">Stdlib & packages</div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <ShieldCheck className="w-4 h-4 text-amber-400" />
            Resolution %
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {rate.toFixed(1)}%
          </div>
          <div className="text-xs text-slate-500 mt-1">Bound accuracy</div>
        </div>
      </div>
    </div>
  );
};
