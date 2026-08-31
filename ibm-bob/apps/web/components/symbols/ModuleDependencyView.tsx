"use client";

import React, { useState, useMemo } from "react";
import { GitFork, Search, ChevronLeft, ChevronRight, Network, ArrowRight } from "lucide-react";

export interface ModuleItem {
  id: string;
  module_name: string;
  qualified_name: string;
  language: string;
  path: string;
}

export interface DependencyItem {
  id: string;
  source_module_id: string;
  target_module_id: string | null;
  dependency_type: string;
  imported_symbol: string | null;
  resolution_status: string;
}

interface ModuleDependencyViewProps {
  modules: ModuleItem[];
  dependencies: DependencyItem[];
}

export const ModuleDependencyView: React.FC<ModuleDependencyViewProps> = ({ modules, dependencies }) => {
  const [filter, setFilter] = useState("");
  const [selectedStatus, setSelectedStatus] = useState<string>("ALL");
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const moduleMap = useMemo(() => new Map(modules.map((m) => [m.id, m])), [modules]);

  const filtered = useMemo(() => {
    return dependencies.filter((dep) => {
      const srcMod = moduleMap.get(dep.source_module_id);
      const tgtMod = dep.target_module_id ? moduleMap.get(dep.target_module_id) : null;
      const srcName = srcMod?.module_name || dep.source_module_id;
      const tgtName = tgtMod ? tgtMod.module_name : dep.imported_symbol || "External";

      const matchesSearch =
        srcName.toLowerCase().includes(filter.toLowerCase()) ||
        tgtName.toLowerCase().includes(filter.toLowerCase()) ||
        dep.dependency_type.toLowerCase().includes(filter.toLowerCase());

      const matchesStatus =
        selectedStatus === "ALL" || dep.resolution_status.toUpperCase() === selectedStatus;

      return matchesSearch && matchesStatus;
    });
  }, [dependencies, moduleMap, filter, selectedStatus]);

  const totalPages = Math.ceil(filtered.length / pageSize) || 1;
  const paginated = useMemo(() => {
    const start = (page - 1) * pageSize;
    return filtered.slice(start, start + pageSize);
  }, [filtered, page]);

  const getStatusBadge = (status: string) => {
    const s = status.toLowerCase();
    if (s === "resolved") {
      return "bg-emerald-500/10 text-emerald-300 border-emerald-500/30";
    }
    if (s === "external") {
      return "bg-purple-500/10 text-purple-300 border-purple-500/30";
    }
    return "bg-amber-500/10 text-amber-300 border-amber-500/30";
  };

  return (
    <div className="glass-card p-5 border border-gray-800/80 rounded-xl bg-gray-900/90 shadow-xl space-y-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-gray-800/60">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-brand-500/10 text-brand-400 border border-brand-500/20">
            <Network className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-white tracking-tight">Module Dependencies Graph</h3>
            <p className="text-xs text-gray-400">
              Inter-module import graphs, inheritances, and external library linkages ({filtered.length} total)
            </p>
          </div>
        </div>

        {/* Filter input */}
        <div className="relative min-w-[240px]">
          <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search module or symbol..."
            value={filter}
            onChange={(e) => {
              setFilter(e.target.value);
              setPage(1);
            }}
            className="w-full pl-9 pr-3 py-1.5 bg-gray-950/80 border border-gray-800 rounded-lg text-xs text-gray-200 placeholder-gray-500 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500/50 transition-all"
          />
        </div>
      </div>

      {/* Status Filter Pills */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 no-scrollbar">
        {["ALL", "RESOLVED", "EXTERNAL", "UNRESOLVED"].map((st) => (
          <button
            key={st}
            onClick={() => {
              setSelectedStatus(st);
              setPage(1);
            }}
            className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-all border whitespace-nowrap ${
              selectedStatus === st
                ? "bg-brand-600/20 text-brand-300 border-brand-500/40 shadow-sm"
                : "bg-gray-950/50 text-gray-400 border-gray-800/60 hover:text-gray-200 hover:bg-gray-800/40"
            }`}
          >
            {st}
          </button>
        ))}
      </div>

      {/* Table */}
      <div className="overflow-x-auto rounded-lg border border-gray-800/60 bg-gray-950/40">
        <table className="w-full text-left text-xs">
          <thead className="bg-gray-950/90 text-gray-400 font-medium uppercase text-[10px] tracking-wider border-b border-gray-800/80">
            <tr>
              <th className="px-4 py-3">Source Module</th>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">Target Module / Symbol</th>
              <th className="px-4 py-3 text-right">Resolution Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800/40">
            {paginated.map((dep) => {
              const srcMod = moduleMap.get(dep.source_module_id);
              const tgtMod = dep.target_module_id ? moduleMap.get(dep.target_module_id) : null;

              return (
                <tr key={dep.id} className="hover:bg-gray-800/40 transition-colors duration-150 text-gray-300">
                  <td className="px-4 py-2.5 font-mono text-brand-300 font-medium">
                    {srcMod?.module_name || dep.source_module_id}
                  </td>
                  <td className="px-4 py-2.5">
                    <span className="px-2 py-0.5 rounded bg-gray-800/80 text-gray-400 text-[10px] font-mono uppercase border border-gray-700/60">
                      {dep.dependency_type}
                    </span>
                  </td>
                  <td className="px-4 py-2.5 font-mono text-white flex items-center gap-2">
                    <ArrowRight className="w-3 h-3 text-gray-500 flex-shrink-0" />
                    {tgtMod ? tgtMod.module_name : dep.imported_symbol || "External"}
                  </td>
                  <td className="px-4 py-2.5 text-right">
                    <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-semibold border ${getStatusBadge(dep.resolution_status)}`}>
                      {dep.resolution_status}
                    </span>
                  </td>
                </tr>
              );
            })}

            {paginated.length === 0 && (
              <tr>
                <td colSpan={4} className="px-4 py-8 text-center text-gray-500">
                  <div className="flex flex-col items-center gap-2">
                    <GitFork className="w-6 h-6 text-gray-600" />
                    <span>No module dependencies recorded matching current filter.</span>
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
