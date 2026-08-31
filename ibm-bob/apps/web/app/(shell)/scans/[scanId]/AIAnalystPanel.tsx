'use client';

import { useState } from 'react';
import {
  AlertTriangle,
  Bot,
  Brain,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Cpu,
  FileCode,
  GitBranch,
  Layers,
  Send,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-react';
import { aiApi, type AIReasoningResponse } from '@/lib/api';

interface Props {
  scanId: string;
}

const REASONING_MODES = [
  { id: 'EXPLAIN', label: 'Explain Code', icon: Brain },
  { id: 'TRACE', label: 'Trace Flow', icon: GitBranch },
  { id: 'IMPACT', label: 'Impact Analysis', icon: Zap },
  { id: 'LOGIC', label: 'Logic Reasoning', icon: Cpu },
  { id: 'ARCHITECTURE', label: 'Architecture Overview', icon: Layers },
  { id: 'INVESTIGATE', label: 'Investigate Finding', icon: AlertTriangle },
];

export function AIAnalystPanel({ scanId }: Props) {
  const [query, setQuery] = useState('');
  const [selectedMode, setSelectedMode] = useState('EXPLAIN');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<AIReasoningResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showEvidence, setShowEvidence] = useState(false);
  const [showClaims, setShowClaims] = useState(false);

  const handleReason = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    try {
      setLoading(true);
      setError(null);
      const res = await aiApi.reason(scanId, query, 'repository', selectedMode);
      setResponse(res);
    } catch (err: any) {
      console.error('AI Reasoning query failed:', err);
      setError(err?.message || 'Failed to generate AI reasoning response.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-3xl bg-slate-900/90 border border-slate-800 p-6 space-y-6 shadow-2xl relative overflow-hidden">
      {/* Background ambient glow */}
      <div className="absolute top-0 right-0 w-80 h-80 bg-cyan-600/10 rounded-full blur-3xl -translate-y-1/2 translate-x-1/4 pointer-events-none" />

      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800/80 pb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-900/40">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-bold text-white tracking-tight">
                AI Code Reasoning Engine (ACRE)
              </h2>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-cyan-500/20 text-cyan-400 border border-cyan-500/30">
                PHASE 9
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Downstream AI reasoning layer grounded by 100% verified static evidence & zero hallucination.
            </p>
          </div>
        </div>

        {/* Mode Selector */}
        <div className="flex items-center gap-1 bg-slate-950 p-1 rounded-xl border border-slate-800">
          {REASONING_MODES.map((m) => {
            const Icon = m.icon;
            const isSelected = selectedMode === m.id;
            return (
              <button
                key={m.id}
                onClick={() => setSelectedMode(m.id)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  isSelected
                    ? 'bg-cyan-500 text-slate-950 shadow-sm font-bold'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                {m.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Query Form */}
      <form onSubmit={handleReason} className="space-y-3">
        <div className="relative">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask AI Analyst anything about repository code, execution traces, control flows, logic findings, or architectural impact..."
            rows={3}
            className="w-full bg-slate-950 border border-slate-800 rounded-2xl p-4 pr-28 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/50 resize-none font-sans"
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="absolute right-3 bottom-3 inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-cyan-500 to-blue-600 text-white disabled:opacity-50 disabled:cursor-not-allowed shadow-md shadow-cyan-900/30 hover:opacity-90 transition-all"
          >
            {loading ? (
              <>
                <Sparkles className="w-4 h-4 animate-spin" />
                Reasoning...
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                Ask ACRE
              </>
            )}
          </button>
        </div>

        {/* Quick Query Suggestions */}
        <div className="flex flex-wrap items-center gap-2 text-xs text-slate-400">
          <span className="text-slate-500 font-semibold">Suggested Prompts:</span>
          <button
            type="button"
            onClick={() => {
              setQuery('What does this repository do and what are its key components?');
              setSelectedMode('EXPLAIN');
            }}
            className="px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 hover:text-slate-200 transition-colors"
          >
            💡 Explain Architecture & Modules
          </button>
          <button
            type="button"
            onClick={() => {
              setQuery('How does input flow from source to database sink across components?');
              setSelectedMode('TRACE');
            }}
            className="px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 hover:text-slate-200 transition-colors"
          >
            🔀 Trace Data & Execution Paths
          </button>
          <button
            type="button"
            onClick={() => {
              setQuery('Explain verified Phase 8 logic findings and un-reachable code paths.');
              setSelectedMode('LOGIC');
            }}
            className="px-2.5 py-1 rounded-lg bg-slate-950 border border-slate-800 hover:border-slate-700 hover:text-slate-200 transition-colors"
          >
            ⚡ Investigate Phase 8 Logic Defect Findings
          </button>
        </div>
      </form>

      {/* Error Display */}
      {error && (
        <div className="p-4 rounded-xl bg-red-950/20 border border-red-500/30 text-red-400 text-xs font-mono">
          {error}
        </div>
      )}

      {/* Reasoning Response View */}
      {response && (
        <div className="space-y-4 pt-4 border-t border-slate-800/80 animate-fadeIn">
          {/* Response Metadata Bar */}
          <div className="flex items-center justify-between flex-wrap gap-2 text-xs bg-slate-950 p-3 rounded-xl border border-slate-800">
            <div className="flex items-center gap-3">
              <span className="flex items-center gap-1.5 text-emerald-400 font-semibold">
                <ShieldCheck className="w-4 h-4" />
                Certainty: <strong className="font-bold">{response.certainty}</strong>
              </span>
              <span className="text-slate-500">•</span>
              <span className="text-slate-400">
                Confidence: <strong className="text-slate-200">{(response.confidence * 100).toFixed(0)}%</strong>
              </span>
              <span className="text-slate-500">•</span>
              <span className="text-slate-400 font-mono">
                Model: <strong className="text-cyan-400">{response.model}</strong>
              </span>
            </div>

            {response.audit && (
              <div className="flex items-center gap-3 text-slate-500 font-mono">
                <span>Latency: {response.audit.latency_ms.toFixed(0)}ms</span>
                <span>Valid Claims: {response.audit.valid_claims}</span>
              </div>
            )}
          </div>

          {/* Response Markdown Body */}
          <div className="p-5 rounded-2xl bg-slate-950/80 border border-slate-800 text-sm text-slate-200 font-sans leading-relaxed whitespace-pre-wrap">
            {response.answer}
          </div>

          {/* Trace Diagram Card if present */}
          {response.trace && (
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
              <h4 className="text-xs font-bold text-cyan-400 uppercase tracking-wider flex items-center gap-2">
                <GitBranch className="w-3.5 h-3.5" />
                Verified Trace Path
              </h4>
              <div className="flex items-center gap-2 text-xs font-mono text-slate-300 flex-wrap">
                <span className="px-2 py-1 bg-emerald-950/40 border border-emerald-500/30 text-emerald-400 rounded">
                  Source: {response.trace.source}
                </span>
                <span>→</span>
                <span className="px-2 py-1 bg-purple-950/40 border border-purple-500/30 text-purple-400 rounded">
                  Target: {response.trace.sink}
                </span>
                <span className="text-slate-500">
                  (Confidence: {(response.trace.confidence * 100).toFixed(0)}%)
                </span>
              </div>
            </div>
          )}

          {/* Expandable Citations & Evidence Drawer Toggle */}
          <div className="flex items-center gap-3 pt-2">
            <button
              type="button"
              onClick={() => setShowEvidence(!showEvidence)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-950 border border-slate-800 text-slate-300 hover:text-white transition-colors"
            >
              <FileCode className="w-3.5 h-3.5 text-cyan-400" />
              Citations ({response.citations.length})
              {showEvidence ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>

            <button
              type="button"
              onClick={() => setShowClaims(!showClaims)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-950 border border-slate-800 text-slate-300 hover:text-white transition-colors"
            >
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              Verified Claims ({response.claims.length})
              {showClaims ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          </div>

          {/* Citations List */}
          {showEvidence && (
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs font-mono">
              <h5 className="font-bold text-slate-300">Grounding Evidence Citations:</h5>
              <div className="space-y-1">
                {response.citations.map((c, i) => (
                  <div key={i} className="text-slate-400 flex items-center gap-2">
                    <span className="text-cyan-400 font-semibold">[{c.type}]</span>
                    {c.file_path && <span>{c.file_path} {c.start_line ? `(L${c.start_line}-L${c.end_line})` : ''}</span>}
                    {c.name && <span className="text-slate-200">Symbol: {c.name}</span>}
                    {c.title && <span className="text-amber-400">Finding: {c.rule_id} — {c.title}</span>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Claims List */}
          {showClaims && (
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs font-sans">
              <h5 className="font-bold text-slate-300">Atomic Claims & Verification Status:</h5>
              <div className="space-y-1.5">
                {response.claims.map((cl, i) => (
                  <div key={i} className="p-2 rounded bg-slate-900/60 border border-slate-800 flex items-start justify-between gap-3">
                    <div>
                      <p className="text-slate-200 font-medium">{cl.statement}</p>
                      {cl.reason && <p className="text-[11px] text-slate-500 mt-0.5">{cl.reason}</p>}
                    </div>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold flex-shrink-0 ${
                      cl.validation_status === 'VALID'
                        ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                        : 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                    }`}>
                      {cl.validation_status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
