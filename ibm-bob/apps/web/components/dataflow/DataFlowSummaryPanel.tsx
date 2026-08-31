'use client';

import { Activity, ArrowRightLeft, Database, Download, HardDrive, Layers, ShieldAlert, Workflow, Zap } from 'lucide-react';
import { reportsApi, type DataFlowSummary } from '@/lib/api';

interface Props {
  summary: DataFlowSummary | null;
}

export function DataFlowSummaryPanel({ summary }: Props) {
  if (!summary) {
    return (
      <div className="p-6 bg-slate-900/60 border border-slate-800 rounded-2xl text-slate-400 text-sm">
        No data flow intelligence available for this scan.
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
            <Workflow className="w-5 h-5 text-cyan-400" />
            Phase 6: Data Flow Intelligence Summary
          </h2>
          <p className="text-xs text-slate-400">
            Static Def-Use chains, reaching definitions, live variables, parameter/return flows, and diagnostics
          </p>
        </div>
        <div className="flex items-center gap-2.5 flex-shrink-0 self-start sm:self-auto">
          <button
            onClick={() => reportsApi.downloadFile(reportsApi.getPhase6ReportUrl(), 'phase-6-report.md')}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-cyan-900/40 transition-all duration-200 active:scale-95 cursor-pointer"
            title="Download Phase 6 Executive & Architectural Report (.md)"
          >
            <Download className="w-3.5 h-3.5" />
            Download Phase 6 Report (.md)
          </button>
          <span className="px-3 py-1 bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 rounded-full text-xs font-semibold">
            Data Flow Graph
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Card 1: Definitions */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>TOTAL DEFINITIONS</span>
            <Database className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-extrabold text-slate-100">
            {new Intl.NumberFormat().format(summary.total_definitions)}
          </div>
          <div className="text-[10px] text-slate-500">
            {summary.parameter_flow_count} Parameter Flows
          </div>
        </div>

        {/* Card 2: Uses */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>TOTAL USES</span>
            <Layers className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-extrabold text-slate-100">
            {new Intl.NumberFormat().format(summary.total_uses)}
          </div>
          <div className="text-[10px] text-slate-500">
            {summary.return_flow_count} Return Value Flows
          </div>
        </div>

        {/* Card 3: Def-Use Chains */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>DEF-USE CHAINS</span>
            <ArrowRightLeft className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-extrabold text-cyan-400">
            {new Intl.NumberFormat().format(summary.total_def_use_edges)}
          </div>
          <div className="text-[10px] text-slate-500">
            {summary.live_variable_count} Live Variables
          </div>
        </div>

        {/* Card 4: Diagnostics & Complexity */}
        <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>DIAGNOSTICS & RISKS</span>
            <ShieldAlert className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-extrabold text-amber-400">
            {summary.uninitialized_use_count + summary.dead_store_count}
          </div>
          <div className="text-[10px] text-slate-500">
            {summary.uninitialized_use_count} Uninit • {summary.dead_store_count} Dead Stores
          </div>
        </div>
      </div>
    </div>
  );
}
