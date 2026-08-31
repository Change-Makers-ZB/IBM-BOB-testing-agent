'use client';

import React from 'react';
import { ProgramEntity } from '@/lib/api';
import { Box, Code, Cpu, Package, ArrowUpRight, AlignLeft } from 'lucide-react';

interface Props {
  entities: ProgramEntity[];
}

export function EntityInspector({ entities }: Props) {
  if (!entities || entities.length === 0) {
    return (
      <div className="p-6 text-slate-500 text-xs font-mono text-center bg-slate-950 border border-slate-800 rounded-lg">
        No program entities extracted for this file.
      </div>
    );
  }

  const getEntityBadge = (type: string) => {
    switch (type.toLowerCase()) {
      case 'class':
      case 'struct':
      case 'interface':
        return 'bg-amber-950/80 text-amber-300 border-amber-800/60';
      case 'function':
      case 'method':
        return 'bg-purple-950/80 text-purple-300 border-purple-800/60';
      case 'import':
      case 'export':
        return 'bg-cyan-950/80 text-cyan-300 border-cyan-800/60';
      default:
        return 'bg-slate-800 text-slate-300 border-slate-700';
    }
  };

  return (
    <div className="bg-slate-950 border border-slate-800 rounded-lg overflow-hidden font-mono text-xs">
      <div className="px-4 py-2.5 bg-slate-900 border-b border-slate-800 flex items-center justify-between">
        <span className="font-semibold text-slate-200 flex items-center gap-2">
          <Box className="w-4 h-4 text-purple-400" />
          Extracted Program Entities
        </span>
        <span className="text-[11px] text-slate-500">{entities.length} entities</span>
      </div>

      <div className="divide-y divide-slate-800/60 max-h-[400px] overflow-y-auto">
        {entities.map((entity, idx) => (
          <div key={idx} className="p-3 hover:bg-slate-900/50 transition-colors">
            <div className="flex items-center justify-between gap-2 mb-1">
              <div className="flex items-center gap-2 truncate">
                <span className={`px-2 py-0.5 rounded text-[10px] uppercase font-bold border ${getEntityBadge(entity.entity_type)}`}>
                  {entity.entity_type}
                </span>
                <span className="font-bold text-slate-100 truncate">{entity.name}</span>
              </div>
              <span className="text-[10px] text-slate-500 font-mono flex-shrink-0">
                L{entity.start_line + 1}:{entity.start_column} - L{entity.end_line + 1}:{entity.end_column}
              </span>
            </div>

            <div className="text-[11px] text-slate-400 truncate font-mono bg-slate-900/80 px-2 py-1 rounded border border-slate-800/80">
              <span className="text-slate-500 mr-1.5">qname:</span>
              <span className="text-indigo-300">{entity.qualified_name}</span>
            </div>

            {entity.entity_metadata && Object.keys(entity.entity_metadata).length > 0 && (
              <div className="mt-1.5 text-[10px] text-slate-400 flex flex-wrap gap-2">
                {Object.entries(entity.entity_metadata).map(([k, v]) => (
                  <span key={k} className="bg-slate-900 px-1.5 py-0.5 rounded border border-slate-800 text-slate-400">
                    <span className="text-slate-500">{k}:</span> {JSON.stringify(v)}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
