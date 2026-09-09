'use client';

import React from 'react';
import { ASTSummary, reportsApi } from '@/lib/api';
import { FileCode, Code, Layers, AlertTriangle, Box, Cpu, Download } from 'lucide-react';

interface Props {
  summary: ASTSummary;
}

export function ASTSummaryPanel({ summary }: Props) {
  if (!summary) return null;

  const handleDownload = () => {
    reportsApi.downloadFile(reportsApi.getPhase2ReportUrl(), 'phase-2-report.md');
  };

  const totalEntities = (summary.total_functions || 0) + (summary.total_classes || 0) + (summary.total_imports || 0) + (summary.total_exports || 0);
  const parseDurationMs = (summary.parse_duration_seconds ?? 0) * 1000;

  return (
    <div className="space-y-4 mb-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <p className="text-xs text-slate-400">
            Tree-sitter static parsing, AST/CST program entity normalization, syntax diagnostics, and entity catalog
          </p>
        </div>
        <div className="flex items-center gap-2.5 flex-shrink-0">
          <button
            onClick={handleDownload}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-purple-900/40 transition-all duration-200 active:scale-95 cursor-pointer"
            title="Download Phase 2 Executive & Architectural Report (.md)"
          >
            <Download className="w-3.5 h-3.5" />
            Download Phase 2 Report (.md)
          </button>
          <span className="px-3 py-1 bg-purple-500/10 border border-purple-500/20 text-purple-400 rounded-full text-xs font-semibold">
            AST / CST Engine
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <FileCode className="w-4 h-4 text-emerald-400" />
            Parsed Files
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.parsed_files}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Failed: {summary.failed_files} | N/A: {summary.unsupported_files}
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Layers className="w-4 h-4 text-purple-400" />
            AST Nodes
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.total_ast_nodes.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Error nodes: {summary.total_syntax_errors}
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Code className="w-4 h-4 text-indigo-400" />
            Program Entities
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {totalEntities.toLocaleString()}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Functions, classes, imports
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            Diagnostics
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.total_syntax_errors}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Syntax errors
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Cpu className="w-4 h-4 text-cyan-400" />
            Parse Time
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {parseDurationMs.toFixed(1)}ms
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Tree-sitter execution
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4">
          <div className="flex items-center gap-2 text-slate-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Box className="w-4 h-4 text-pink-400" />
            Functions
          </div>
          <div className="text-2xl font-bold text-slate-100 font-mono">
            {summary.total_functions}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Methods & Functions
          </div>
        </div>
      </div>
    </div>
  );
}
