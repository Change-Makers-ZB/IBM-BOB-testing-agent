'use client';

import { useEffect, useState } from 'react';
import { ArrowRightLeft, Database, Layers, RefreshCw, Search } from 'lucide-react';
import { dataFlowApi, type DataDefinition, type DataFlowEdge, type DataUse } from '@/lib/api';

interface Props {
  scanId: string;
}

export function DataFlowExplorer({ scanId }: Props) {
  const [activeTab, setActiveTab] = useState<'defs' | 'uses' | 'edges'>('defs');
  const [defs, setDefs] = useState<DataDefinition[]>([]);
  const [uses, setUses] = useState<DataUse[]>([]);
  const [edges, setEdges] = useState<DataFlowEdge[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      try {
        const [dRes, uRes, eRes] = await Promise.all([
          dataFlowApi.listDefinitions(scanId, 50, 0),
          dataFlowApi.listUses(scanId, 50, 0),
          dataFlowApi.listEdges(scanId, 50, 0),
        ]);
        setDefs(dRes.items);
        setUses(uRes.items);
        setEdges(eRes.items);
      } catch {
        // Optional
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [scanId]);

  const filteredDefs = defs.filter((d) => d.symbol_name.toLowerCase().includes(search.toLowerCase()));
  const filteredUses = uses.filter((u) => u.symbol_name.toLowerCase().includes(search.toLowerCase()));
  const filteredEdges = edges.filter(
    (e) =>
      e.edge_type.toLowerCase().includes(search.toLowerCase()) ||
      (e.source_symbol_id && e.source_symbol_id.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div className="rounded-2xl bg-slate-950 border border-slate-800 p-6 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setActiveTab('defs')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'defs' ? 'bg-indigo-600 text-white' : 'bg-slate-900 text-slate-400 hover:text-slate-200'
            }`}
          >
            <Database className="w-3.5 h-3.5" />
            Definitions ({defs.length})
          </button>
          <button
            onClick={() => setActiveTab('uses')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'uses' ? 'bg-purple-600 text-white' : 'bg-slate-900 text-slate-400 hover:text-slate-200'
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            Uses ({uses.length})
          </button>
          <button
            onClick={() => setActiveTab('edges')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
              activeTab === 'edges' ? 'bg-cyan-600 text-white' : 'bg-slate-900 text-slate-400 hover:text-slate-200'
            }`}
          >
            <ArrowRightLeft className="w-3.5 h-3.5" />
            Data Flow Edges ({edges.length})
          </button>
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
          <input
            type="text"
            placeholder="Filter symbols or edges..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-slate-900 border border-slate-800 rounded-xl pl-9 pr-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-mono"
          />
        </div>
      </div>

      {loading ? (
        <div className="py-8 text-center text-xs text-slate-500 flex items-center justify-center gap-2">
          <RefreshCw className="w-4 h-4 animate-spin text-cyan-400" />
          Loading Phase 6 Data Flow Graph...
        </div>
      ) : (
        <div className="overflow-x-auto">
          {activeTab === 'defs' && (
            <table className="w-full text-left text-xs font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase text-[10px]">
                  <th className="py-2.5 px-3">Symbol Name</th>
                  <th className="py-2.5 px-3">Definition Type</th>
                  <th className="py-2.5 px-3">Line</th>
                  <th className="py-2.5 px-3">CFG Block</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-900 text-slate-300">
                {filteredDefs.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-900/50">
                    <td className="py-2 px-3 font-semibold text-slate-100">{d.symbol_name}</td>
                    <td className="py-2 px-3">
                      <span className="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 text-[10px]">
                        {d.definition_type}
                      </span>
                    </td>
                    <td className="py-2 px-3 text-slate-400">L{d.source_line}</td>
                    <td className="py-2 px-3 text-slate-500">{d.block_id.substring(0, 8)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {activeTab === 'uses' && (
            <table className="w-full text-left text-xs font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase text-[10px]">
                  <th className="py-2.5 px-3">Symbol Name</th>
                  <th className="py-2.5 px-3">Use Type</th>
                  <th className="py-2.5 px-3">Line</th>
                  <th className="py-2.5 px-3">CFG Block</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-900 text-slate-300">
                {filteredUses.map((u) => (
                  <tr key={u.id} className="hover:bg-slate-900/50">
                    <td className="py-2 px-3 font-semibold text-slate-100">{u.symbol_name}</td>
                    <td className="py-2 px-3">
                      <span className="px-2 py-0.5 rounded bg-purple-500/10 text-purple-400 border border-purple-500/20 text-[10px]">
                        {u.use_type}
                      </span>
                    </td>
                    <td className="py-2 px-3 text-slate-400">L{u.source_line}</td>
                    <td className="py-2 px-3 text-slate-500">{u.block_id.substring(0, 8)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {activeTab === 'edges' && (
            <table className="w-full text-left text-xs font-mono border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 uppercase text-[10px]">
                  <th className="py-2.5 px-3">Edge Type</th>
                  <th className="py-2.5 px-3">Source Line</th>
                  <th className="py-2.5 px-3">Target Line</th>
                  <th className="py-2.5 px-3">Confidence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-900 text-slate-300">
                {filteredEdges.map((e) => (
                  <tr key={e.id} className="hover:bg-slate-900/50">
                    <td className="py-2 px-3">
                      <span className="px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 text-[10px]">
                        {e.edge_type}
                      </span>
                    </td>
                    <td className="py-2 px-3 text-slate-400">L{e.source_line}</td>
                    <td className="py-2 px-3 text-slate-400">L{e.target_line}</td>
                    <td className="py-2 px-3 text-emerald-400 font-semibold">{e.confidence}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}
