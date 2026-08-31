"use client";

import React, { useState, useMemo } from "react";
import { Search, ChevronLeft, ChevronRight, Code2, Box, ArrowRightLeft, Variable, Tag } from "lucide-react";

export interface SymbolItem {
  id: string;
  name: string;
  qualified_name: string;
  symbol_kind: string;
  language: string;
  visibility: string;
  is_exported: boolean;
  start_line: number;
  end_line: number;
}

interface SymbolExplorerProps {
  symbols: SymbolItem[];
  onSelectSymbol?: (symbol: SymbolItem) => void;
}

export const SymbolExplorer: React.FC<SymbolExplorerProps> = ({ symbols, onSelectSymbol }) => {
  const [filter, setFilter] = useState("");
  const [selectedKind, setSelectedKind] = useState<string>("ALL");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const pageSize = 12;

  // Extract unique kinds for tab filters
  const kinds = useMemo(() => {
    const set = new Set(symbols.map((s) => s.symbol_kind.toUpperCase()));
    return ["ALL", ...Array.from(set).sort()];
  }, [symbols]);

  // Filter symbols based on search text and kind filter
  const filtered = useMemo(() => {
    return symbols.filter((s) => {
      const matchesSearch =
        s.name.toLowerCase().includes(filter.toLowerCase()) ||
        s.qualified_name.toLowerCase().includes(filter.toLowerCase()) ||
        s.language.toLowerCase().includes(filter.toLowerCase());
      
      const matchesKind = selectedKind === "ALL" || s.symbol_kind.toUpperCase() === selectedKind;
      return matchesSearch && matchesKind;
    });
  }, [symbols, filter, selectedKind]);

  // Pagination slice
  const totalPages = Math.ceil(filtered.length / pageSize) || 1;
  const paginated = useMemo(() => {
    const start = (page - 1) * pageSize;
    return filtered.slice(start, start + pageSize);
  }, [filtered, page]);

  const getKindBadgeClass = (kind: string) => {
    const k = kind.toLowerCase();
    if (k.includes("class") || k.includes("interface") || k.includes("enum")) {
      return "bg-purple-500/10 text-purple-300 border-purple-500/30";
    }
    if (k.includes("function") || k.includes("method")) {
      return "bg-indigo-500/10 text-indigo-300 border-indigo-500/30";
    }
    if (k.includes("import") || k.includes("module") || k.includes("package")) {
      return "bg-amber-500/10 text-amber-300 border-amber-500/30";
    }
    if (k.includes("variable") || k.includes("constant") || k.includes("property")) {
      return "bg-emerald-500/10 text-emerald-300 border-emerald-500/30";
    }
    return "bg-gray-800 text-gray-300 border-gray-700";
  };

  return (
    <div className="glass-card p-5 border border-gray-800/80 rounded-xl bg-gray-900/90 shadow-xl space-y-4">
      {/* Header & Search */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-gray-800/60">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
            <Code2 className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-white tracking-tight">Symbol Intelligence Explorer</h3>
            <p className="text-xs text-gray-400">
              Showing {filtered.length} indexed program symbols across lexical scopes
            </p>
          </div>
        </div>

        {/* Search input */}
        <div className="relative min-w-[240px]">
          <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search name, qname..."
            value={filter}
            onChange={(e) => {
              setFilter(e.target.value);
              setPage(1);
            }}
            className="w-full pl-9 pr-3 py-1.5 bg-gray-950/80 border border-gray-800 rounded-lg text-xs text-gray-200 placeholder-gray-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500/50 transition-all"
          />
        </div>
      </div>

      {/* Kind Filter Tabs */}
      {kinds.length > 1 && (
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1 no-scrollbar">
          {kinds.map((k) => (
            <button
              key={k}
              onClick={() => {
                setSelectedKind(k);
                setPage(1);
              }}
              className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-all flex items-center gap-1.5 border whitespace-nowrap ${
                selectedKind === k
                  ? "bg-brand-600/20 text-brand-300 border-brand-500/40 shadow-sm"
                  : "bg-gray-950/50 text-gray-400 border-gray-800/60 hover:text-gray-200 hover:bg-gray-800/40"
              }`}
            >
              <Tag className="w-3 h-3 opacity-60" />
              {k}
            </button>
          ))}
        </div>
      )}

      {/* Table */}
      <div className="overflow-x-auto rounded-lg border border-gray-800/60 bg-gray-950/40">
        <table className="w-full text-left text-xs">
          <thead className="bg-gray-950/90 text-gray-400 font-medium uppercase text-[10px] tracking-wider border-b border-gray-800/80">
            <tr>
              <th className="px-4 py-3">Symbol Name</th>
              <th className="px-4 py-3">Kind</th>
              <th className="px-4 py-3">Fully Qualified Name</th>
              <th className="px-4 py-3">Language</th>
              <th className="px-4 py-3 text-right">Location</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800/40">
            {paginated.map((sym) => (
              <tr
                key={sym.id}
                onClick={() => {
                  setSelectedId(sym.id);
                  if (onSelectSymbol) onSelectSymbol(sym);
                }}
                className={`cursor-pointer transition-colors duration-150 ${
                  selectedId === sym.id
                    ? "bg-brand-950/40 text-brand-200 font-medium border-l-2 border-l-brand-500"
                    : "hover:bg-gray-800/40 text-gray-300"
                }`}
              >
                <td className="px-4 py-2.5 font-mono text-white font-medium flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-brand-400 opacity-75" />
                  {sym.name}
                </td>
                <td className="px-4 py-2.5">
                  <span className={`px-2 py-0.5 rounded-md text-[10px] font-semibold border ${getKindBadgeClass(sym.symbol_kind)}`}>
                    {sym.symbol_kind}
                  </span>
                </td>
                <td className="px-4 py-2.5 font-mono text-gray-400 text-[11px] truncate max-w-xs" title={sym.qualified_name}>
                  {sym.qualified_name}
                </td>
                <td className="px-4 py-2.5">
                  <span className="px-2 py-0.5 rounded bg-gray-800/80 text-gray-300 text-[10px] font-mono uppercase">
                    {sym.language}
                  </span>
                </td>
                <td className="px-4 py-2.5 text-right font-mono text-[11px] text-gray-400">
                  L{sym.start_line + 1} - L{sym.end_line + 1}
                </td>
              </tr>
            ))}

            {paginated.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-gray-500">
                  <div className="flex flex-col items-center gap-2">
                    <Box className="w-6 h-6 text-gray-600" />
                    <span>No symbols matching current filters.</span>
                  </div>
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Controls */}
      <div className="flex items-center justify-between pt-2 px-1 text-xs text-gray-400">
        <div>
          Page <span className="font-semibold text-white">{page}</span> of <span className="font-semibold text-white">{totalPages}</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => Math.max(p - 1, 1))}
            className="p-1.5 rounded-lg border border-gray-800 bg-gray-950 text-gray-300 hover:bg-gray-800 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            disabled={page >= totalPages}
            onClick={() => setPage((p) => Math.min(p + 1, totalPages))}
            className="p-1.5 rounded-lg border border-gray-800 bg-gray-950 text-gray-300 hover:bg-gray-800 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
