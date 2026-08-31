'use client';

import React, { useState, useEffect } from 'react';
import { knowledgeGraphApi, KnowledgeGraphNodeItem, KnowledgeGraphEdgeItem } from '@/lib/api';

interface Props {
  node: KnowledgeGraphNodeItem | null;
  onClose: () => void;
}

export function NodeDetailModal({ node, onClose }: Props) {
  const [neighbors, setNeighbors] = useState<KnowledgeGraphNodeItem[]>([]);
  const [edges, setEdges] = useState<KnowledgeGraphEdgeItem[]>([]);
  const [provenance, setProvenance] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    if (!node) return;
    const nodeId = node.id;
    async function loadData() {
      setLoading(true);
      try {
        const [nbrRes, provRes] = await Promise.all([
          knowledgeGraphApi.getNeighbors(nodeId, 1, 50),
          knowledgeGraphApi.getProvenance(nodeId),
        ]);
        setNeighbors(nbrRes.neighbors);
        setEdges(nbrRes.edges);
        setProvenance(provRes);
      } catch (err) {
        console.error('Failed to load node details', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [node]);

  if (!node) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-slate-900 border border-slate-700 rounded-xl max-w-3xl w-full max-h-[85vh] overflow-y-auto p-6 shadow-2xl text-slate-100">
        <div className="flex items-center justify-between border-b border-slate-800 pb-4 mb-4">
          <div>
            <span className="text-[10px] font-mono uppercase tracking-wider text-purple-400 font-bold">
              {node.node_type} NODE
            </span>
            <h3 className="text-xl font-bold text-slate-100 mt-0.5">{node.display_name}</h3>
            <p className="text-xs font-mono text-slate-400 truncate max-w-lg">{node.canonical_key}</p>
          </div>
          <button
            onClick={onClose}
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg text-xs text-slate-300 transition"
          >
            ✕ Close
          </button>
        </div>

        {loading ? (
          <div className="py-12 text-center text-slate-400 text-sm">
            Loading node neighborhood and provenance...
          </div>
        ) : (
          <div className="space-y-6 text-xs">
            {/* Metadata Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 bg-slate-800/40 border border-slate-800 p-3 rounded-lg">
              <div>
                <span className="text-slate-400 block text-[10px]">Phase Origin</span>
                <span className="font-mono text-purple-300 font-semibold">{node.phase_origin}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Semantic Status</span>
                <span className="font-mono text-emerald-300 font-semibold">{node.semantic_status}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Language</span>
                <span className="font-mono text-slate-200">{node.language || 'N/A'}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px]">Source Location</span>
                <span className="font-mono text-slate-200">
                  {node.start_line ? `L${node.start_line}-L${node.end_line || node.start_line}` : 'N/A'}
                </span>
              </div>
            </div>

            {/* Neighborhood Edges */}
            <div>
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
                Connected Relationships ({edges.length})
              </h4>
              {edges.length === 0 ? (
                <div className="text-slate-500 italic py-2">No connected edges.</div>
              ) : (
                <div className="space-y-2 max-h-48 overflow-y-auto">
                  {edges.map((e) => {
                    const isOutgoing = e.source_node_id === node.id;
                    const otherId = isOutgoing ? e.target_node_id : e.source_node_id;
                    const otherNode = neighbors.find((n) => n.id === otherId);

                    return (
                      <div
                        key={e.id}
                        className="bg-slate-800/60 border border-slate-700/60 p-2.5 rounded-lg flex items-center justify-between font-mono text-[11px]"
                      >
                        <div className="flex items-center gap-2">
                          <span className={isOutgoing ? 'text-indigo-400' : 'text-amber-400'}>
                            {isOutgoing ? '➔ OUTGOING' : '⬅ INCOMING'}
                          </span>
                          <span className="px-2 py-0.5 bg-slate-900 text-purple-300 rounded font-bold">
                            {e.edge_type}
                          </span>
                        </div>
                        <div className="text-slate-300 truncate max-w-xs" title={otherNode?.qualified_name || otherId}>
                          {otherNode?.display_name || otherId}
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Raw Provenance & Metadata */}
            {provenance && (
              <div>
                <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
                  Full Provenance Record
                </h4>
                <pre className="bg-slate-950 border border-slate-800 p-3 rounded-lg text-[11px] font-mono text-emerald-400 overflow-x-auto">
                  {JSON.stringify(provenance, null, 2)}
                </pre>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
