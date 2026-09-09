'use client';

import React from 'react';
import { KnowledgeGraphSummaryResponse } from '@/lib/api';

interface Props {
  summary: KnowledgeGraphSummaryResponse;
}

export function KnowledgeGraphSummaryPanel({ summary }: Props) {
  if (!summary || !summary.snapshot) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl mb-8 text-slate-100">
        <div className="flex items-center justify-between mb-4 pb-3 border-b border-slate-800">
          <div>
            <h2 className="text-xl font-bold bg-gradient-to-r from-purple-400 via-indigo-400 to-blue-400 bg-clip-text text-transparent">
              Phase 7: Unified Code Knowledge Graph (UCKG)
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Consolidated deterministic semantic graph representing Phases 1–6 static analysis.
            </p>
          </div>
          <span className="px-3 py-1 bg-purple-500/10 text-purple-400 border border-purple-500/20 text-xs font-semibold rounded-full">
            Phase 7 Processing
          </span>
        </div>
        <p className="text-xs text-slate-400 font-mono">Knowledge Graph metrics and snapshot are currently initializing or empty for this scan.</p>
      </div>
    );
  }

  const { snapshot, metrics } = summary;

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl mb-8 text-slate-100">
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-slate-800">
        <div>
          <h2 className="text-xl font-bold bg-gradient-to-r from-purple-400 via-indigo-400 to-blue-400 bg-clip-text text-transparent">
            Phase 7: Unified Code Knowledge Graph (UCKG)
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Consolidated deterministic semantic graph representing Phases 1–6 static analysis.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="px-3 py-1 bg-purple-500/10 text-purple-400 border border-purple-500/20 text-xs font-semibold rounded-full">
            Schema v{snapshot.schema_version}
          </span>
          <span className="px-3 py-1 bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-semibold rounded-full">
            {snapshot.status}
          </span>
        </div>
      </div>

      {/* Metrics Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg p-4">
          <div className="text-xs text-slate-400 font-medium">Total Graph Nodes</div>
          <div className="text-2xl font-black text-purple-400 mt-1">{snapshot.node_count.toLocaleString()}</div>
          <div className="text-[10px] text-slate-500 mt-1">Canonical Entities</div>
        </div>

        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg p-4">
          <div className="text-xs text-slate-400 font-medium">Total Graph Edges</div>
          <div className="text-2xl font-black text-indigo-400 mt-1">{snapshot.edge_count.toLocaleString()}</div>
          <div className="text-[10px] text-slate-500 mt-1">Typed Relationships</div>
        </div>

        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg p-4">
          <div className="text-xs text-slate-400 font-medium">Provenance Completeness</div>
          <div className="text-2xl font-black text-blue-400 mt-1">{snapshot.provenance_completeness}%</div>
          <div className="text-[10px] text-slate-500 mt-1">Origin Phase Tracked</div>
        </div>

        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg p-4">
          <div className="text-xs text-slate-400 font-medium">Resolution Rate</div>
          <div className="text-2xl font-black text-emerald-400 mt-1">{snapshot.resolution_rate}%</div>
          <div className="text-[10px] text-slate-500 mt-1">Exact Relationships</div>
        </div>

        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg p-4">
          <div className="text-xs text-slate-400 font-medium">Orphan Nodes</div>
          <div className="text-2xl font-black text-amber-400 mt-1">{snapshot.orphan_count}</div>
          <div className="text-[10px] text-slate-500 mt-1">Isolated Entities</div>
        </div>

        <div className="bg-slate-800/50 border border-slate-700/50 rounded-lg p-4">
          <div className="text-xs text-slate-400 font-medium">Duplicate Count</div>
          <div className="text-2xl font-black text-rose-400 mt-1">{snapshot.duplicate_count}</div>
          <div className="text-[10px] text-slate-500 mt-1">Canonical Key Collisions</div>
        </div>
      </div>

      {/* Nodes by Type Breakdown */}
      {metrics && metrics.nodes_by_type && (
        <div className="mt-6 pt-4 border-t border-slate-800">
          <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
            Node Classification Distribution
          </h3>
          <div className="flex flex-wrap gap-2">
            {Object.entries(metrics.nodes_by_type as Record<string, number>).map(([type, count]) => (
              <div
                key={type}
                className="px-3 py-1.5 bg-slate-800/80 border border-slate-700 rounded-md flex items-center gap-2 text-xs"
              >
                <span className="text-slate-300 font-mono">{type}</span>
                <span className="px-1.5 py-0.5 bg-slate-900 text-purple-300 font-bold rounded text-[11px]">
                  {count}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
