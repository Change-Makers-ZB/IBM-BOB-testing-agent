'use client';

import { Activity, GitCommit, Layers, Link2, Target, AlertTriangle, Download } from 'lucide-react';
import { reportsApi, type CallGraphSummary } from '@/lib/api';

interface Props {
  summary: CallGraphSummary | null;
}

export function CallGraphSummaryPanel({ summary }: Props) {
  if (!summary) {
    return (
      <div className="p-6 bg-slate-900/60 border border-slate-800 rounded-2xl text-slate-400 text-sm">
        No call graph data available for this scan.
      </div>
    );
  }

  const rate = summary.resolution_rate_percentage;

  const handleDownload = () => {
    reportsApi.downloadFile(reportsApi.getPhase4ReportUrl(), 'phase-4-report.md');
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
            <GitCommit className="w-5 h-5 text-indigo-400" />
            Phase 4: Call Graph Intelligence Summary
          </h2>
          <p className="text-xs text-slate-400">
            Static caller → callee invocation relationships and dispatch target metrics
          </p>
        </div>
        <div className="flex items-center gap-2.5 flex-shrink-0 self-start sm:self-auto">
          <button
            onClick={handleDownload}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-400 hover:to-purple-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-indigo-900/40 transition-all duration-200 active:scale-95 cursor-pointer"
            title="Download Phase 4 Executive & Architectural Report (.md)"
          >
            <Download className="w-3.5 h-3.5" />
            Download Phase 4 Report (.md)
          </button>
          <span className="px-3 py-1 bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 rounded-full text-xs font-semibold">
            Static Call Graph
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Card 1: Total Call Sites */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>TOTAL CALL SITES</span>
            <Layers className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-extrabold text-slate-100">
            {new Intl.NumberFormat().format(summary.total_call_sites)}
          </div>
          <div className="text-[10px] text-slate-500">
            Invocation expressions in AST
          </div>
        </div>

        {/* Card 2: Total Call Edges */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>TOTAL CALL EDGES</span>
            <Link2 className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-extrabold text-slate-100">
            {new Intl.NumberFormat().format(summary.total_call_edges)}
          </div>
          <div className="text-[10px] text-slate-500">
            Directed caller → callee pairs
          </div>
        </div>

        {/* Card 3: Resolution Rate */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>RESOLUTION RATE</span>
            <Target className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-extrabold text-emerald-400">
            {rate.toFixed(1)}%
          </div>
          <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden mt-1">
            <div
              className="bg-gradient-to-r from-indigo-500 to-emerald-400 h-full rounded-full"
              style={{ width: `${Math.min(rate, 100)}%` }}
            />
          </div>
        </div>

        {/* Card 4: Unresolved / External */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>UNRESOLVED / EXTERNAL</span>
            <AlertTriangle className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-extrabold text-amber-400">
            {summary.unresolved_calls} / {summary.external_calls}
          </div>
          <div className="text-[10px] text-slate-500">
            Dynamic or standard library calls
          </div>
        </div>
      </div>
    </div>
  );
}
