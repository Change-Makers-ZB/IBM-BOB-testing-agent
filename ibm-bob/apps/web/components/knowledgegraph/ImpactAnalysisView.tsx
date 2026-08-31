'use client';

import React, { useState, useEffect } from 'react';
import { knowledgeGraphApi, ImpactAnalysisResponse, KnowledgeGraphNodeItem } from '@/lib/api';

interface Props {
  scanId: string;
  node: KnowledgeGraphNodeItem | null;
  onClose: () => void;
}

export function ImpactAnalysisView({ scanId, node, onClose }: Props) {
  const [impact, setImpact] = useState<ImpactAnalysisResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    if (!node) return;
    const nodeId = node.id;
    async function loadImpact() {
      setLoading(true);
      try {
        const res = await knowledgeGraphApi.getImpact(scanId, nodeId, 5);
        setImpact(res);
      } catch (err) {
        console.error('Failed to load impact analysis', err);
      } finally {
        setLoading(false);
      }
    }
    loadImpact();
  }, [scanId, node]);

  if (!node) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-4xl w-full max-h-[85vh] overflow-y-auto p-6 shadow-2xl text-slate-100">
        <div className="flex items-center justify-between border-b border-slate-800 pb-4 mb-4">
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-amber-400 font-bold">
              CHANGE IMPACT ANALYSIS
            </span>
            <h3 className="text-xl font-bold text-slate-100 mt-0.5">{node.display_name}</h3>
            <p className="text-xs font-mono text-slate-400">{node.qualified_name}</p>
          </div>
          <button
            onClick={onClose}
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg text-xs text-slate-300 transition"
          >
            ✕ Close
          </button>
        </div>

        {loading || !impact ? (
          <div className="py-12 text-center text-slate-400 text-sm">
            Computing transitive graph impact analysis...
          </div>
        ) : (
          <div className="space-y-6 text-xs">
            {/* Header Badge */}
            <div className="flex items-center justify-between bg-slate-800/50 border border-slate-700 p-4 rounded-xl">
              <div>
                <div className="text-xs text-slate-400 font-medium">Estimated Impact Level</div>
                <div className="text-2xl font-black mt-1">
                  <span
                    className={
                      impact.impact_level === 'HIGH'
                        ? 'text-rose-400'
                        : impact.impact_level === 'MEDIUM'
                        ? 'text-amber-400'
                        : 'text-emerald-400'
                    }
                  >
                    {impact.impact_level} IMPACT
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-6 text-center">
                <div>
                  <div className="text-slate-400 text-[10px]">Direct Callers</div>
                  <div className="text-lg font-bold text-purple-400">{impact.direct_callers_count}</div>
                </div>
                <div>
                  <div className="text-slate-400 text-[10px]">Transitive Callers</div>
                  <div className="text-lg font-bold text-indigo-400">{impact.transitive_callers_count}</div>
                </div>
                <div>
                  <div className="text-slate-400 text-[10px]">Affected Files</div>
                  <div className="text-lg font-bold text-blue-400">{impact.dependent_files_count}</div>
                </div>
              </div>
            </div>

            {/* Direct Callers */}
            <div>
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
                Direct Callers ({impact.direct_callers.length})
              </h4>
              {impact.direct_callers.length === 0 ? (
                <div className="text-slate-500 italic py-2">No direct callers found.</div>
              ) : (
                <div className="space-y-1.5">
                  {impact.direct_callers.map((c) => (
                    <div
                      key={c.id}
                      className="bg-slate-800/60 border border-slate-700/60 px-3 py-2 rounded-lg flex items-center justify-between font-mono"
                    >
                      <span className="text-slate-200 font-semibold">{c.name}</span>
                      <span className="text-slate-400 text-[11px] truncate max-w-xs">{c.qualified_name}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Affected Files */}
            <div>
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
                Affected Files ({impact.affected_files.length})
              </h4>
              {impact.affected_files.length === 0 ? (
                <div className="text-slate-500 italic py-2">No affected files.</div>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {impact.affected_files.map((f) => (
                    <span
                      key={f}
                      className="px-2.5 py-1 bg-slate-800 border border-slate-700 rounded text-[11px] font-mono text-emerald-300"
                    >
                      {f}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
