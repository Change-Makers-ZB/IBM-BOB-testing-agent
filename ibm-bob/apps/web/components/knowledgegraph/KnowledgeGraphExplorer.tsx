'use client';

import React, { useState, useEffect } from 'react';
import { knowledgeGraphApi, KnowledgeGraphNodeItem } from '@/lib/api';

interface Props {
  scanId: string;
  onSelectNode: (node: KnowledgeGraphNodeItem) => void;
  onSelectImpactNode: (node: KnowledgeGraphNodeItem) => void;
}

export function KnowledgeGraphExplorer({ scanId, onSelectNode, onSelectImpactNode }: Props) {
  const [nodes, setNodes] = useState<KnowledgeGraphNodeItem[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [nodeType, setNodeType] = useState<string>('');
  const [search, setSearch] = useState<string>('');
  const [page, setPage] = useState<number>(0);

  const limit = 20;

  useEffect(() => {
    async function loadNodes() {
      setLoading(true);
      try {
        const res = await knowledgeGraphApi.listNodes(
          scanId,
          nodeType || undefined,
          undefined,
          limit,
          page * limit
        );
        setNodes(res.items);
        setTotal(res.total);
      } catch (err) {
        console.error('Failed to load knowledge graph nodes', err);
      } finally {
        setLoading(false);
      }
    }
    loadNodes();
  }, [scanId, nodeType, page]);

  const filteredNodes = nodes.filter((n) =>
    search
      ? n.display_name.toLowerCase().includes(search.toLowerCase()) ||
        n.qualified_name.toLowerCase().includes(search.toLowerCase())
      : true
  );

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl mb-8 text-slate-100">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h3 className="text-lg font-bold text-slate-100">Knowledge Graph Explorer</h3>
          <p className="text-xs text-slate-400">
            Browse canonical nodes, search qualified names, inspect phase provenance, and trigger impact analysis.
          </p>
        </div>

        {/* Filter Controls */}
        <div className="flex flex-wrap items-center gap-3">
          <input
            type="text"
            placeholder="Search node name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="px-3 py-1.5 bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-purple-500 w-48"
          />

          <select
            value={nodeType}
            onChange={(e) => {
              setNodeType(e.target.value);
              setPage(0);
            }}
            className="px-3 py-1.5 bg-slate-800 border border-slate-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-purple-500"
          >
            <option value="">All Node Types</option>
            <option value="FILE">FILE</option>
            <option value="FUNCTION">FUNCTION</option>
            <option value="METHOD">METHOD</option>
            <option value="CLASS">CLASS</option>
            <option value="SYMBOL">SYMBOL</option>
            <option value="DEPENDENCY">DEPENDENCY</option>
            <option value="CALL_SITE">CALL_SITE</option>
            <option value="BASIC_BLOCK">BASIC_BLOCK</option>
            <option value="DEFINITION">DEFINITION</option>
            <option value="USE">USE</option>
          </select>
        </div>
      </div>

      {/* Node Table */}
      {loading ? (
        <div className="py-12 text-center text-slate-400 text-sm">
          Loading Knowledge Graph nodes...
        </div>
      ) : filteredNodes.length === 0 ? (
        <div className="py-12 text-center text-slate-500 text-sm">
          No Knowledge Graph nodes found matching filters.
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-800/80 text-slate-400 uppercase tracking-wider text-[10px]">
              <tr>
                <th className="px-4 py-3">Node Type</th>
                <th className="px-4 py-3">Display Name</th>
                <th className="px-4 py-3">Qualified Name</th>
                <th className="px-4 py-3">Phase Origin</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredNodes.map((n) => (
                <tr key={n.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="px-4 py-3 font-mono font-bold">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] ${
                        n.node_type === 'FUNCTION' || n.node_type === 'METHOD'
                          ? 'bg-purple-500/20 text-purple-300 border border-purple-500/30'
                          : n.node_type === 'CLASS'
                          ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30'
                          : n.node_type === 'FILE'
                          ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
                          : n.node_type === 'BASIC_BLOCK'
                          ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
                          : 'bg-slate-700 text-slate-300'
                      }`}
                    >
                      {n.node_type}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-semibold text-slate-100">{n.display_name}</td>
                  <td className="px-4 py-3 font-mono text-slate-400 truncate max-w-xs" title={n.qualified_name}>
                    {n.qualified_name}
                  </td>
                  <td className="px-4 py-3 text-slate-400 font-mono text-[11px]">{n.phase_origin}</td>
                  <td className="px-4 py-3 text-slate-400 font-mono text-[11px]">
                    {n.start_line ? `L${n.start_line}` : '-'}
                  </td>
                  <td className="px-4 py-3 text-right space-x-2">
                    <button
                      onClick={() => onSelectNode(n)}
                      className="px-2.5 py-1 bg-purple-600/20 hover:bg-purple-600/40 text-purple-300 border border-purple-500/30 rounded text-xs transition"
                    >
                      Inspect Node
                    </button>
                    <button
                      onClick={() => onSelectImpactNode(n)}
                      className="px-2.5 py-1 bg-amber-600/20 hover:bg-amber-600/40 text-amber-300 border border-amber-500/30 rounded text-xs transition"
                    >
                      Impact Analysis
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination Bar */}
      <div className="flex items-center justify-between mt-4 pt-4 border-t border-slate-800 text-xs text-slate-400">
        <div>
          Showing {page * limit + 1} to {Math.min((page + 1) * limit, total)} of {total} nodes
        </div>
        <div className="flex items-center gap-2">
          <button
            disabled={page === 0}
            onClick={() => setPage((p) => p - 1)}
            className="px-3 py-1 bg-slate-800 border border-slate-700 rounded disabled:opacity-40 text-slate-200"
          >
            Previous
          </button>
          <button
            disabled={(page + 1) * limit >= total}
            onClick={() => setPage((p) => p + 1)}
            className="px-3 py-1 bg-slate-800 border border-slate-700 rounded disabled:opacity-40 text-slate-200"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
