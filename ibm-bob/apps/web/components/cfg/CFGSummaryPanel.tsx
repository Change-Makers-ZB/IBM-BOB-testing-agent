'use client';

import { Activity, Download, GitBranch, Layers, Network, Repeat, Zap } from 'lucide-react';
import { reportsApi, type CFGSummary } from '@/lib/api';

interface Props {
  summary: CFGSummary | null;
}

export function CFGSummaryPanel({ summary }: Props) {
  if (!summary) {
    return (
      <div className="p-6 bg-slate-900/60 border border-slate-800 rounded-2xl text-slate-400 text-sm">
        No control flow data available for this scan.
      </div>
    );
  }

  const avgComp = summary.average_cyclomatic_complexity;

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
            <GitBranch className="w-5 h-5 text-indigo-400" />
            Phase 5: Control Flow Intelligence Summary
          </h2>
          <p className="text-xs text-slate-400">
            Deterministic Basic Block CFG construction, branch decisions, loop structures, and cyclomatic complexity
          </p>
        </div>
        <div className="flex items-center gap-2.5 flex-shrink-0">
          <button
            onClick={() => reportsApi.downloadFile(reportsApi.getPhase5ReportUrl(), 'phase-5-report.md')}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-400 hover:to-purple-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-indigo-900/40 transition-all duration-200 active:scale-95 cursor-pointer"
            title="Download Phase 5 Executive & Architectural Report (.md)"
          >
            <Download className="w-3.5 h-3.5" />
            Download Phase 5 Report (.md)
          </button>
          <span className="px-3 py-1 bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 rounded-full text-xs font-semibold">
            Control Flow Graphs
          </span>
        </div>
      </div>


      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Card 1: Total CFGs */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>TOTAL CFGs</span>
            <Layers className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-extrabold text-slate-100">
            {new Intl.NumberFormat().format(summary.total_cfgs)}
          </div>
          <div className="text-[10px] text-slate-500">
            Functions & methods analyzed
          </div>
        </div>

        {/* Card 2: Basic Blocks */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>BASIC BLOCKS</span>
            <Network className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-extrabold text-slate-100">
            {new Intl.NumberFormat().format(summary.total_basic_blocks)}
          </div>
          <div className="text-[10px] text-slate-500">
            Single-entry statement sequences
          </div>
        </div>

        {/* Card 3: CFG Edges & Branches */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>EDGES & BRANCHES</span>
            <Repeat className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-extrabold text-cyan-400">
            {new Intl.NumberFormat().format(summary.total_edges)}
          </div>
          <div className="text-[10px] text-slate-500">
            {summary.total_branches} Branches • {summary.total_loops} Loops
          </div>
        </div>

        {/* Card 4: Avg Cyclomatic Complexity */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>AVG CYCLOMATIC COMPLEXITY</span>
            <Zap className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-extrabold text-emerald-400">
            {avgComp.toFixed(1)}
          </div>
          <div className="text-[10px] text-slate-500">
            Formula M = E - N + 2P (Max: {summary.max_cyclomatic_complexity})
          </div>
        </div>
      </div>
    </div>
  );
}
