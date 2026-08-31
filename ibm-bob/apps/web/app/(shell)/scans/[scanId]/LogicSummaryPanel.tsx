'use client';

import { ShieldAlert, AlertTriangle, Info, CheckCircle2, Cpu, FileCode2 } from 'lucide-react';
import { LogicSummaryResponse } from '@/lib/api';

interface Props {
  summary: LogicSummaryResponse | null;
}

export default function LogicSummaryPanel({ summary }: Props) {
  if (!summary) {
    return (
      <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 text-gray-400 text-sm">
        No logic intelligence metrics available for this scan.
      </div>
    );
  }

  const critical = summary.critical_findings || 0;
  const high = summary.high_findings || 0;
  const medium = summary.medium_findings || 0;
  const low = summary.low_findings || 0;
  const info = summary.info_findings || 0;

  return (
    <div className="space-y-6">
      {/* Header Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-4">
        <div className="p-4 rounded-2xl bg-gradient-to-br from-red-950/40 to-red-900/20 border border-red-800/40 backdrop-blur-xl">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-red-300">Critical</span>
            <ShieldAlert className="w-4 h-4 text-red-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-red-100">{critical}</div>
          <div className="text-[11px] text-red-400/80 mt-1">Immediate Logic Defects</div>
        </div>

        <div className="p-4 rounded-2xl bg-gradient-to-br from-amber-950/40 to-amber-900/20 border border-amber-800/40 backdrop-blur-xl">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-amber-300">High</span>
            <AlertTriangle className="w-4 h-4 text-amber-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-amber-100">{high}</div>
          <div className="text-[11px] text-amber-400/80 mt-1">High Severity Risks</div>
        </div>

        <div className="p-4 rounded-2xl bg-gradient-to-br from-yellow-950/40 to-yellow-900/20 border border-yellow-800/40 backdrop-blur-xl">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-yellow-300">Medium</span>
            <AlertTriangle className="w-4 h-4 text-yellow-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-yellow-100">{medium}</div>
          <div className="text-[11px] text-yellow-400/80 mt-1">Subsumed/Redundant Checks</div>
        </div>

        <div className="p-4 rounded-2xl bg-gradient-to-br from-blue-950/40 to-blue-900/20 border border-blue-800/40 backdrop-blur-xl">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-blue-300">Low</span>
            <Info className="w-4 h-4 text-blue-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-blue-100">{low}</div>
          <div className="text-[11px] text-blue-400/80 mt-1">Dead Stores & Code Smells</div>
        </div>

        <div className="p-4 rounded-2xl bg-gradient-to-br from-purple-950/40 to-purple-900/20 border border-purple-800/40 backdrop-blur-xl">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-purple-300">Informational</span>
            <CheckCircle2 className="w-4 h-4 text-purple-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-purple-100">{info}</div>
          <div className="text-[11px] text-purple-400/80 mt-1">Contracts & Invariants</div>
        </div>
      </div>

      {/* Summary Metadata Banner */}
      <div className="p-4 rounded-2xl bg-gray-900/80 border border-gray-800 flex flex-wrap items-center justify-between gap-4 text-xs">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-xl bg-cyan-500/20 flex items-center justify-center text-cyan-400 font-bold">
            <Cpu className="w-4 h-4" />
          </div>
          <div>
            <div className="font-bold text-gray-200">Phase 8 Logic Intelligence Engine</div>
            <div className="text-gray-400">100% Deterministic Static Analysis (Zero Code Execution / Zero LLM)</div>
          </div>
        </div>
        <div className="flex items-center gap-6">
          <div>
            <span className="text-gray-400">Total Findings:</span>{' '}
            <span className="font-mono font-bold text-white">{summary.total_findings}</span>
          </div>
          <div>
            <span className="text-gray-400">Confirmed:</span>{' '}
            <span className="font-mono font-bold text-emerald-400">{summary.confirmed_findings}</span>
          </div>
          <div>
            <span className="text-gray-400">Probable:</span>{' '}
            <span className="font-mono font-bold text-amber-400">{summary.probable_findings}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
