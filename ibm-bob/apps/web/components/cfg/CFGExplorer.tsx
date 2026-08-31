'use client';

import { useEffect, useState } from 'react';
import { Activity, ArrowRight, CheckCircle2, ChevronRight, GitBranch, Layers, Search } from 'lucide-react';
import { cfgApi, type CFGBlockItem, type CFGEdgeItem, type CFGItem } from '@/lib/api';

interface Props {
  scanId: string;
}

export function CFGExplorer({ scanId }: Props) {
  const [cfgs, setCfgs] = useState<CFGItem[]>([]);
  const [selectedCfg, setSelectedCfg] = useState<CFGItem | null>(null);
  const [blocks, setBlocks] = useState<CFGBlockItem[]>([]);
  const [edges, setEdges] = useState<CFGEdgeItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [detailsLoading, setDetailsLoading] = useState(false);

  useEffect(() => {
    async function loadCFGs() {
      try {
        setLoading(true);
        const res = await cfgApi.listCFGs(scanId, 100, 0);
        setCfgs(res.items);
        if (res.items.length > 0) {
          setSelectedCfg(res.items[0]);
        }
      } catch (err) {
        console.error('Failed to load CFGs:', err);
      } finally {
        setLoading(false);
      }
    }
    loadCFGs();
  }, [scanId]);

  useEffect(() => {
    if (!selectedCfg) return;
    const cfgId = selectedCfg.id;
    async function loadCFGDetails() {
      try {
        setDetailsLoading(true);
        const [blockRes, edgeRes] = await Promise.all([
          cfgApi.getBlocks(cfgId),
          cfgApi.getEdges(cfgId),
        ]);
        setBlocks(blockRes);
        setEdges(edgeRes);
      } catch (err) {
        console.error('Failed to load CFG details:', err);
      } finally {
        setDetailsLoading(false);
      }
    }
    loadCFGDetails();
  }, [selectedCfg]);

  const filteredCFGs = cfgs.filter(c =>
    c.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (loading) {
    return (
      <div className="p-8 text-center text-slate-400 text-sm bg-slate-900/40 border border-slate-800 rounded-2xl animate-pulse">
        Loading Phase 5 Control Flow Graphs...
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Left Sidebar: CFG Function Selector */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4 space-y-3 flex flex-col h-[650px]">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <GitBranch className="w-4 h-4 text-indigo-400" />
            Control Flow Units
          </h3>
          <span className="text-xs text-slate-500 font-mono">
            {filteredCFGs.length} / {cfgs.length}
          </span>
        </div>

        {/* Search Bar */}
        <div className="relative">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-500" />
          <input
            type="text"
            placeholder="Search function or method..."
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-xl pl-9 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500/50"
          />
        </div>

        {/* CFG Function List */}
        <div className="flex-1 overflow-y-auto space-y-1.5 pr-1">
          {filteredCFGs.map((c, index) => {
            const isSelected = selectedCfg?.id === c.id;
            return (
              <button
                key={c.id}
                onClick={() => setSelectedCfg(c)}
                className={`w-full text-left p-3 rounded-xl border transition-all ${
                  isSelected
                    ? 'bg-indigo-600/15 border-indigo-500/40 text-slate-100 shadow-md shadow-indigo-950/20'
                    : 'bg-slate-950/50 border-slate-800/80 text-slate-400 hover:border-slate-700 hover:text-slate-200'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <div className="flex items-center gap-1.5 truncate max-w-[190px]">
                    <span className="font-mono text-xs font-semibold text-slate-200 truncate">
                      {c.name}
                    </span>
                    <span className="text-[10px] font-mono text-slate-500 bg-slate-900 px-1 py-0.2 rounded border border-slate-800 flex-shrink-0">
                      #{index + 1}
                    </span>
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      c.cyclomatic_complexity > 10
                        ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                        : c.cyclomatic_complexity > 5
                        ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                        : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                    }`}
                  >
                    M={c.cyclomatic_complexity}
                  </span>
                </div>
                <div className="flex items-center justify-between text-[11px] text-slate-500">
                  <span>{c.total_blocks} Blocks • {c.total_edges} Edges</span>
                  {c.total_branches > 0 && (
                    <span className="text-indigo-400">{c.total_branches} Br</span>
                  )}
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Right Column: CFG Details & Basic Block Visualizer */}
      <div className="lg:col-span-2 bg-slate-900/80 border border-slate-800 rounded-2xl p-6 flex flex-col h-[650px] space-y-4 overflow-hidden">
        {selectedCfg ? (
          <>
            {/* Header */}
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h3 className="text-base font-bold text-slate-100 font-mono">
                  {selectedCfg.name}
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">
                  CFG ID: <span className="font-mono text-slate-500">{selectedCfg.id}</span>
                </p>
              </div>
              <div className="flex items-center gap-3">
                <div className="text-right">
                  <div className="text-xs font-semibold text-slate-300">
                    Cyclomatic Complexity
                  </div>
                  <div className="text-sm font-extrabold text-emerald-400">
                    M = {selectedCfg.cyclomatic_complexity}
                  </div>
                </div>
              </div>
            </div>

            {/* Block & Edge Stats */}
            <div className="grid grid-cols-4 gap-3">
              <div className="p-2.5 bg-slate-950/60 border border-slate-800/80 rounded-xl text-center">
                <div className="text-[10px] text-slate-500 font-medium">BASIC BLOCKS</div>
                <div className="text-sm font-bold text-slate-200">{selectedCfg.total_blocks}</div>
              </div>
              <div className="p-2.5 bg-slate-950/60 border border-slate-800/80 rounded-xl text-center">
                <div className="text-[10px] text-slate-500 font-medium">EDGES</div>
                <div className="text-sm font-bold text-purple-400">{selectedCfg.total_edges}</div>
              </div>
              <div className="p-2.5 bg-slate-950/60 border border-slate-800/80 rounded-xl text-center">
                <div className="text-[10px] text-slate-500 font-medium">BRANCHES</div>
                <div className="text-sm font-bold text-indigo-400">{selectedCfg.total_branches}</div>
              </div>
              <div className="p-2.5 bg-slate-950/60 border border-slate-800/80 rounded-xl text-center">
                <div className="text-[10px] text-slate-500 font-medium">LOOPS</div>
                <div className="text-sm font-bold text-cyan-400">{selectedCfg.total_loops}</div>
              </div>
            </div>

            {/* Interactive CFG Basic Block List */}
            <div className="flex-1 overflow-y-auto space-y-3 pr-2 pt-2">
              <h4 className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Basic Block Structure & Flow Transitions
              </h4>

              {detailsLoading ? (
                <div className="text-center py-10 text-slate-500 text-xs">
                  Loading Basic Blocks & Edges...
                </div>
              ) : (
                <div className="space-y-3">
                  {blocks.map(b => {
                    const outgoingEdges = edges.filter(e => e.source_block_id === b.id);
                    return (
                      <div
                        key={b.id}
                        className={`p-3.5 rounded-xl border transition-all ${
                          b.is_entry
                            ? 'bg-emerald-950/20 border-emerald-500/30'
                            : b.is_exit
                            ? 'bg-purple-950/20 border-purple-500/30'
                            : b.block_type === 'CONDITION'
                            ? 'bg-indigo-950/20 border-indigo-500/30'
                            : 'bg-slate-950/80 border-slate-800'
                        }`}
                      >
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                                b.is_entry
                                  ? 'bg-emerald-500/20 text-emerald-400'
                                  : b.is_exit
                                  ? 'bg-purple-500/20 text-purple-400'
                                  : b.block_type === 'CONDITION'
                                  ? 'bg-indigo-500/20 text-indigo-400'
                                  : 'bg-slate-800 text-slate-300'
                              }`}
                            >
                              {b.block_type}
                            </span>
                            <span className="font-mono text-xs font-semibold text-slate-200">
                              Block #{b.sequence_number}
                            </span>
                          </div>
                          <span className="text-[11px] text-slate-500 font-mono">
                            L{b.start_line} - L{b.end_line} • {b.statement_count} Stmts
                          </span>
                        </div>

                        {/* Outgoing Control Flow Edges */}
                        {outgoingEdges.length > 0 && (
                          <div className="mt-2.5 pt-2 border-t border-slate-800/80 space-y-1">
                            <div className="text-[10px] font-medium text-slate-500 uppercase">
                              Transitions (Edges):
                            </div>
                            {outgoingEdges.map(e => (
                              <div
                                key={e.id}
                                className="flex items-center justify-between text-xs font-mono bg-slate-900/60 px-2.5 py-1 rounded border border-slate-800/50"
                              >
                                <div className="flex items-center gap-2 text-slate-300">
                                  <span>{b.block_type}</span>
                                  <ArrowRight className="w-3 h-3 text-slate-500" />
                                  <span className="text-indigo-400">
                                    Target (Line {e.target_line || 'EXIT'})
                                  </span>
                                </div>
                                <span
                                  className={`px-1.5 py-0.2 rounded text-[10px] ${
                                    e.edge_type === 'TRUE_BRANCH'
                                      ? 'bg-emerald-500/20 text-emerald-400'
                                      : e.edge_type === 'FALSE_BRANCH'
                                      ? 'bg-red-500/20 text-red-400'
                                      : 'bg-slate-800 text-slate-400'
                                  }`}
                                >
                                  {e.edge_type} {e.condition ? `(${e.condition})` : ''}
                                </span>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </>
        ) : (
          <div className="flex items-center justify-center h-full text-slate-500 text-sm">
            Select a control flow unit on the left to inspect its basic blocks and flow transitions.
          </div>
        )}
      </div>
    </div>
  );
}
