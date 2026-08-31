'use client';

import { useState } from 'react';
import { Search, Filter, HelpCircle, X, ShieldAlert, AlertTriangle, Info, CheckCircle2, ChevronRight } from 'lucide-react';
import { LogicFindingItem, logicApi } from '@/lib/api';

interface Props {
  scanId: string;
  initialFindings: LogicFindingItem[];
}

export default function LogicFindingsExplorer({ scanId, initialFindings }: Props) {
  const [findings, setFindings] = useState<LogicFindingItem[]>(initialFindings);
  const [search, setSearch] = useState('');
  const [selectedSeverity, setSelectedSeverity] = useState<string>('ALL');
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [activeWhyFinding, setActiveWhyFinding] = useState<any | null>(null);
  const [loadingWhy, setLoadingWhy] = useState(false);

  const filtered = findings.filter((f) => {
    const matchesSearch =
      search === '' ||
      f.title.toLowerCase().includes(search.toLowerCase()) ||
      f.description.toLowerCase().includes(search.toLowerCase()) ||
      f.rule_id.toLowerCase().includes(search.toLowerCase());
    const matchesSeverity = selectedSeverity === 'ALL' || f.severity === selectedSeverity;
    const matchesCategory = selectedCategory === 'ALL' || f.category === selectedCategory;
    return matchesSearch && matchesSeverity && matchesCategory;
  });

  async function handleOpenWhy(findingId: string) {
    setLoadingWhy(true);
    try {
      const whyData = await logicApi.getWhy(findingId);
      setActiveWhyFinding(whyData);
    } catch (err) {
      console.error('Failed to load Why data:', err);
    } finally {
      setLoadingWhy(false);
    }
  }

  function getSeverityBadge(sev: string) {
    switch (sev) {
      case 'CRITICAL':
        return <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-950/80 text-red-300 border border-red-800/60">CRITICAL</span>;
      case 'HIGH':
        return <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-950/80 text-amber-300 border border-amber-800/60">HIGH</span>;
      case 'MEDIUM':
        return <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-yellow-950/80 text-yellow-300 border border-yellow-800/60">MEDIUM</span>;
      case 'LOW':
        return <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-950/80 text-blue-300 border border-blue-800/60">LOW</span>;
      default:
        return <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-purple-950/80 text-purple-300 border border-purple-800/60">INFO</span>;
    }
  }

  return (
    <div className="space-y-4">
      {/* Controls Bar */}
      <div className="p-4 rounded-2xl bg-gray-900 border border-gray-800 flex flex-wrap items-center justify-between gap-4">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search findings by title, description, or rule ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 rounded-xl bg-gray-950 border border-gray-800 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div className="flex items-center gap-3">
          <select
            value={selectedSeverity}
            onChange={(e) => setSelectedSeverity(e.target.value)}
            className="px-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs font-semibold text-gray-300 focus:outline-none focus:border-cyan-500 cursor-pointer"
          >
            <option value="ALL">All Severities</option>
            <option value="CRITICAL">Critical</option>
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
            <option value="INFO">Info</option>
          </select>

          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="px-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs font-semibold text-gray-300 focus:outline-none focus:border-cyan-500 cursor-pointer"
          >
            <option value="ALL">All Categories</option>
            <option value="REACHABILITY">Reachability</option>
            <option value="CONDITION">Condition</option>
            <option value="CONTRADICTION">Contradiction</option>
            <option value="REDUNDANCY">Redundancy</option>
            <option value="NULLABILITY">Nullability</option>
            <option value="RETURN_FLOW">Return Flow</option>
            <option value="TERMINATION">Termination</option>
            <option value="EXCEPTION">Exception</option>
            <option value="RESOURCE_LIFECYCLE">Resource Lifecycle</option>
          </select>
        </div>
      </div>

      {/* Findings Table */}
      <div className="rounded-2xl bg-gray-900 border border-gray-800 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-gray-950/80 text-gray-400 font-semibold border-b border-gray-800 uppercase tracking-wider text-[10px]">
              <tr>
                <th className="p-3">Severity</th>
                <th className="p-3">Rule ID</th>
                <th className="p-3">Title & Description</th>
                <th className="p-3">Category</th>
                <th className="p-3">Location</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800/60">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={6} className="p-8 text-center text-gray-500">
                    No logic findings match your filters.
                  </td>
                </tr>
              ) : (
                filtered.map((f) => (
                  <tr key={f.id} className="hover:bg-white/[0.02] transition-colors">
                    <td className="p-3 font-mono">{getSeverityBadge(f.severity)}</td>
                    <td className="p-3 font-mono text-cyan-400 font-bold">{f.rule_id}</td>
                    <td className="p-3">
                      <div className="font-bold text-gray-200">{f.title}</div>
                      <div className="text-gray-400 text-[11px] line-clamp-1 mt-0.5">{f.description}</div>
                    </td>
                    <td className="p-3">
                      <span className="px-2 py-0.5 rounded-lg bg-gray-800 text-gray-300 font-mono text-[10px]">
                        {f.category}
                      </span>
                    </td>
                    <td className="p-3 font-mono text-gray-400 text-[11px]">
                      {f.source_location?.line ? `Line ${f.source_location.line}` : '—'}
                    </td>
                    <td className="p-3 text-right">
                      <button
                        onClick={() => handleOpenWhy(f.id)}
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-950/60 hover:bg-cyan-900/80 text-cyan-300 border border-cyan-800/50 text-[11px] font-semibold transition-colors cursor-pointer"
                      >
                        <HelpCircle className="w-3.5 h-3.5" />
                        Why?
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Why Evidence Drawer */}
      {activeWhyFinding && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex justify-end">
          <div className="w-full max-w-xl bg-gray-900 border-l border-gray-800 h-full p-6 overflow-y-auto space-y-6 shadow-2xl animate-in slide-in-from-right">
            <div className="flex items-center justify-between border-b border-gray-800 pb-4">
              <div>
                <span className="text-xs font-mono font-bold text-cyan-400">{activeWhyFinding.rule_id}</span>
                <h3 className="text-base font-bold text-white mt-1">{activeWhyFinding.title}</h3>
              </div>
              <button
                onClick={() => setActiveWhyFinding(null)}
                className="p-1 rounded-lg bg-gray-800 text-gray-400 hover:text-white cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <h4 className="text-xs font-bold uppercase text-gray-400 mb-1">Deterministic Reason</h4>
                <div className="p-3 rounded-xl bg-gray-950 border border-gray-800 text-xs text-gray-200 font-mono">
                  {activeWhyFinding.reason}
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase text-gray-400 mb-2">Static Explanation Chain</h4>
                <div className="space-y-2">
                  {activeWhyFinding.explanation_chain?.map((step: any) => (
                    <div key={step.step} className="p-3 rounded-xl bg-gray-950/60 border border-gray-800 flex items-start gap-3 text-xs">
                      <div className="w-6 h-6 rounded-full bg-cyan-500/20 text-cyan-400 font-bold flex items-center justify-center flex-shrink-0 font-mono">
                        {step.step}
                      </div>
                      <div>
                        <span className="text-[10px] font-mono text-cyan-400 uppercase font-semibold">{step.phase}</span>
                        <p className="text-gray-300 mt-0.5">{step.description}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {activeWhyFinding.evidence && activeWhyFinding.evidence.length > 0 && (
                <div>
                  <h4 className="text-xs font-bold uppercase text-gray-400 mb-2">Supporting Static Evidence</h4>
                  <div className="space-y-2">
                    {activeWhyFinding.evidence.map((ev: any, idx: number) => (
                      <div key={idx} className="p-3 rounded-xl bg-gray-950 border border-gray-800 text-xs space-y-1">
                        <div className="flex items-center justify-between">
                          <span className="font-mono text-[10px] text-purple-400 font-bold">{ev.evidence_type}</span>
                        </div>
                        <p className="text-gray-300">{ev.description}</p>
                        {ev.snippet && (
                          <pre className="p-2 rounded-lg bg-black text-emerald-400 font-mono text-[11px] overflow-x-auto mt-1">
                            {ev.snippet}
                          </pre>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
