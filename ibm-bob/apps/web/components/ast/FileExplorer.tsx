'use client';

import React, { useState } from 'react';
import { astApi, ASTNode, ProgramEntity, ASTDiagnostic } from '@/lib/api';
import { ASTTreeView } from './ASTTreeView';
import { EntityInspector } from './EntityInspector';
import { FileCode, Folder, FolderOpen, AlertTriangle, Layers, Box, Cpu, Search, Loader2 } from 'lucide-react';

interface Props {
  scanId: string;
}

export function FileExplorer({ scanId }: Props) {
  const [selectedFileId, setSelectedFileId] = useState<string | null>(null);
  const [fileIdInput, setFileIdInput] = useState<string>('');
  const [activeTab, setActiveTab] = useState<'entities' | 'tree' | 'diagnostics'>('entities');

  const [loading, setLoading] = useState<boolean>(false);
  const [astNodes, setAstNodes] = useState<ASTNode[]>([]);
  const [entities, setEntities] = useState<ProgramEntity[]>([]);
  const [diagnostics, setDiagnostics] = useState<ASTDiagnostic[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadFileData = async (id: string) => {
    if (!id.trim()) return;
    setLoading(true);
    setErrorMsg(null);
    setSelectedFileId(id);

    try {
      const [astRes, entRes, diagRes] = await Promise.allSettled([
        astApi.getFileAst(id),
        astApi.getFileEntities(id),
        astApi.getFileDiagnostics(id),
      ]);

      if (astRes.status === 'fulfilled') {
        setAstNodes(astRes.value.nodes || []);
      } else {
        setAstNodes([]);
      }

      if (entRes.status === 'fulfilled') {
        setEntities(entRes.value.items || []);
      } else {
        setEntities([]);
      }

      if (diagRes.status === 'fulfilled') {
        setDiagnostics(diagRes.value.items || []);
      } else {
        setDiagnostics([]);
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to load file details');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden font-mono">
      <div className="px-5 py-4 border-b border-slate-800 flex items-center justify-between bg-slate-950">
        <div className="flex items-center gap-2">
          <FolderOpen className="w-5 h-5 text-indigo-400" />
          <h3 className="text-sm font-bold text-slate-100">
            AST File & Entity Explorer
          </h3>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="text"
            placeholder="Enter File UUID..."
            value={fileIdInput}
            onChange={(e) => setFileIdInput(e.target.value)}
            className="bg-slate-900 border border-slate-800 rounded px-3 py-1 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 w-64"
          />
          <button
            onClick={() => loadFileData(fileIdInput)}
            disabled={loading || !fileIdInput}
            className="btn-primary text-xs px-3 py-1 flex items-center gap-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded font-medium disabled:opacity-50"
          >
            {loading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Search className="w-3.5 h-3.5" />}
            Inspect File
          </button>
        </div>
      </div>

      {!selectedFileId ? (
        <div className="p-8 text-center text-slate-500 text-xs">
          Enter a scanned File ID above to inspect its AST nodes, program entities, and diagnostics.
        </div>
      ) : loading ? (
        <div className="p-12 text-center text-slate-400 text-xs flex items-center justify-center gap-2">
          <Loader2 className="w-4 h-4 animate-spin text-indigo-400" />
          Loading AST structure and entities...
        </div>
      ) : errorMsg ? (
        <div className="p-6 text-center text-rose-400 text-xs bg-rose-950/20 border-b border-rose-900/30">
          {errorMsg}
        </div>
      ) : (
        <div className="p-4 space-y-4">
          {/* Sub-tabs */}
          <div className="flex border-b border-slate-800 text-xs">
            <button
              onClick={() => setActiveTab('entities')}
              className={`px-4 py-2 font-medium flex items-center gap-1.5 border-b-2 transition-colors ${
                activeTab === 'entities'
                  ? 'border-indigo-500 text-indigo-400 bg-slate-800/40'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Box className="w-3.5 h-3.5" /> Entities ({entities.length})
            </button>
            <button
              onClick={() => setActiveTab('tree')}
              className={`px-4 py-2 font-medium flex items-center gap-1.5 border-b-2 transition-colors ${
                activeTab === 'tree'
                  ? 'border-indigo-500 text-indigo-400 bg-slate-800/40'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Layers className="w-3.5 h-3.5" /> AST Tree ({astNodes.length})
            </button>
            <button
              onClick={() => setActiveTab('diagnostics')}
              className={`px-4 py-2 font-medium flex items-center gap-1.5 border-b-2 transition-colors ${
                activeTab === 'diagnostics'
                  ? 'border-indigo-500 text-indigo-400 bg-slate-800/40'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <AlertTriangle className="w-3.5 h-3.5 text-amber-400" /> Diagnostics ({diagnostics.length})
            </button>
          </div>

          {/* Active Tab View */}
          {activeTab === 'entities' && <EntityInspector entities={entities} />}
          {activeTab === 'tree' && <ASTTreeView nodes={astNodes} />}
          {activeTab === 'diagnostics' && (
            <div className="bg-slate-950 border border-slate-800 rounded-lg p-4 font-mono text-xs">
              {diagnostics.length === 0 ? (
                <div className="text-slate-500 text-center py-4">No syntax error diagnostics for this file.</div>
              ) : (
                <div className="space-y-2">
                  {diagnostics.map((d, i) => (
                    <div key={i} className="p-3 bg-rose-950/30 border border-rose-900/50 rounded text-rose-300">
                      <div className="flex items-center justify-between font-bold mb-1">
                        <span className="uppercase text-[10px] bg-rose-900/80 px-1.5 py-0.5 rounded">{d.severity}</span>
                        <span>Line {d.start_line + 1}:{d.start_column}</span>
                      </div>
                      <div>{d.message}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
