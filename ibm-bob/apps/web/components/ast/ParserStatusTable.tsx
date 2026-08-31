'use client';

import React from 'react';
import { ParserStatusEntry } from '@/lib/api';
import { CheckCircle2, AlertCircle, HelpCircle, XCircle } from 'lucide-react';

interface Props {
  entries: ParserStatusEntry[];
}

export function ParserStatusTable({ entries }: Props) {
  if (!entries || entries.length === 0) {
    return (
      <div className="text-slate-500 text-sm p-4 font-mono">
        No parser status data available.
      </div>
    );
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg overflow-hidden">
      <div className="px-4 py-3 border-b border-slate-800 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-200 font-mono">
          Language Parser Breakdown
        </h3>
        <span className="text-xs text-slate-500 font-mono">
          {entries.length} languages evaluated
        </span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead className="bg-slate-950 text-slate-400 border-b border-slate-800 uppercase">
            <tr>
              <th className="px-4 py-2">Language</th>
              <th className="px-4 py-2">Level</th>
              <th className="px-4 py-2">Parser Engine</th>
              <th className="px-4 py-2">Status</th>
              <th className="px-4 py-2 text-right">Files</th>
              <th className="px-4 py-2 text-right">Errors</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/50 text-slate-300">
            {entries.map((entry, idx) => (
              <tr key={idx} className="hover:bg-slate-800/30 transition-colors">
                <td className="px-4 py-2 font-medium text-slate-100">
                  {entry.language}
                </td>
                <td className="px-4 py-2">
                  <span
                    className={`inline-block px-2 py-0.5 rounded text-[10px] font-bold ${
                      entry.parser_level === 1
                        ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                        : entry.parser_level === 2
                        ? 'bg-blue-950 text-blue-400 border border-blue-800'
                        : 'bg-amber-950 text-amber-400 border border-amber-800'
                    }`}
                  >
                    Level {entry.parser_level}
                  </span>
                </td>
                <td className="px-4 py-2 text-slate-400">
                  {entry.parser_name} <span className="text-slate-600">v{entry.parser_version}</span>
                </td>
                <td className="px-4 py-2">
                  <div className="flex items-center gap-1.5">
                    {entry.status === 'success' && (
                      <>
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                        <span className="text-emerald-400">Success</span>
                      </>
                    )}
                    {entry.status === 'success_with_errors' && (
                      <>
                        <AlertCircle className="w-3.5 h-3.5 text-amber-400" />
                        <span className="text-amber-400">Syntax Errors</span>
                      </>
                    )}
                    {entry.status === 'failed' && (
                      <>
                        <XCircle className="w-3.5 h-3.5 text-rose-400" />
                        <span className="text-rose-400">Failed</span>
                      </>
                    )}
                    {entry.status === 'unsupported' && (
                      <>
                        <HelpCircle className="w-3.5 h-3.5 text-slate-500" />
                        <span className="text-slate-500">Unsupported</span>
                      </>
                    )}
                  </div>
                </td>
                <td className="px-4 py-2 text-right font-mono text-slate-200">
                  {entry.file_count}
                </td>
                <td className="px-4 py-2 text-right font-mono text-slate-400">
                  {entry.error_count > 0 ? (
                    <span className="text-rose-400 font-bold">{entry.error_count}</span>
                  ) : (
                    '0'
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
