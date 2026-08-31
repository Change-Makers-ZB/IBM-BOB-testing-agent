'use client';

import { useEffect, useState } from 'react';
import {
  AlertOctagon,
  AlertTriangle,
  CheckCircle2,
  ChevronRight,
  FileCheck,
  FileCode,
  Flame,
  GitPullRequest,
  Layers,
  ListFilter,
  Plus,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  TestTube2,
  Zap,
} from 'lucide-react';
import {
  qaApi,
  type QARiskItem,
  type QASummaryResponse,
  type RegressionImpactItem,
  type RequirementItem,
  type TestCaseItem,
  type TestGapItem,
} from '@/lib/api';

interface Props {
  scanId: string;
}

export function QADashboardPanel({ scanId }: Props) {
  const [summary, setSummary] = useState<QASummaryResponse | null>(null);
  const [activeTab, setActiveTab] = useState<'OVERVIEW' | 'REQUIREMENTS' | 'TEST_GAPS' | 'RISKS' | 'REGRESSION' | 'AI_GENERATOR'>('OVERVIEW');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [reqs, setReqs] = useState<RequirementItem[]>([]);
  const [gaps, setGaps] = useState<TestGapItem[]>([]);
  const [risks, setRisks] = useState<QARiskItem[]>([]);
  const [regressions, setRegressions] = useState<RegressionImpactItem[]>([]);
  const [tests, setTests] = useState<TestCaseItem[]>([]);

  // Generator modal state
  const [genTarget, setGenTarget] = useState('');
  const [genReqTitle, setGenReqTitle] = useState('');
  const [genLoading, setGenLoading] = useState(false);
  const [genResult, setGenResult] = useState<any>(null);

  useEffect(() => {
    async function loadQAData() {
      try {
        setLoading(true);
        setError(null);
        const sumData = await qaApi.getSummary(scanId);
        setSummary(sumData);

        const [rData, gData, rkData, regData, tData] = await Promise.all([
          qaApi.getRequirements(scanId).catch(() => []),
          qaApi.getTestGaps(scanId).catch(() => []),
          qaApi.getRisks(scanId).catch(() => []),
          qaApi.getRegression(scanId).catch(() => []),
          qaApi.getTests(scanId).catch(() => []),
        ]);

        setReqs(rData);
        setGaps(gData);
        setRisks(rkData);
        setRegressions(regData);
        setTests(tData);
      } catch (err: any) {
        console.error('Failed to load QA data:', err);
        setError(err?.message || 'Failed to load QA intelligence summary.');
      } finally {
        setLoading(false);
      }
    }
    loadQAData();
  }, [scanId]);

  const handleGenerateScenario = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!genTarget.trim()) return;

    try {
      setGenLoading(true);
      const res = await qaApi.generateScenario(scanId, genTarget, genReqTitle || undefined);
      setGenResult(res);
    } catch (err: any) {
      console.error('Scenario generation failed:', err);
    } finally {
      setGenLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="rounded-3xl bg-slate-900/90 border border-slate-800 p-8 flex items-center justify-center space-x-3 text-slate-400">
        <RefreshCw className="w-5 h-5 animate-spin text-cyan-400" />
        <span className="text-sm font-medium">Running Phase 10 QA Intelligence Analysis...</span>
      </div>
    );
  }

  return (
    <div className="rounded-3xl bg-slate-900/90 border border-slate-800 p-6 space-y-6 shadow-2xl relative overflow-hidden">
      {/* Ambient background glow */}
      <div className="absolute top-0 left-1/3 w-96 h-96 bg-purple-600/10 rounded-full blur-3xl -translate-y-1/2 pointer-events-none" />

      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800/80 pb-4 flex-wrap gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-purple-900/40">
            <TestTube2 className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-bold text-white tracking-tight">
                QA Intelligence & Intelligent Test Engine
              </h2>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-purple-500/20 text-purple-400 border border-purple-500/30">
                PHASE 10
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Evidence-based QA risk scoring, requirement traceability, test gap discovery, and draft test scenario generation.
            </p>
          </div>
        </div>

        {/* Sub-tab Navigation */}
        <div className="flex items-center gap-1 bg-slate-950 p-1 rounded-xl border border-slate-800 text-xs">
          {[
            { id: 'OVERVIEW', label: 'Overview', icon: Layers },
            { id: 'REQUIREMENTS', label: `Requirements (${summary?.total_requirements || 0})`, icon: FileCheck },
            { id: 'TEST_GAPS', label: `Test Gaps (${summary?.total_gaps || 0})`, icon: AlertTriangle },
            { id: 'RISKS', label: `QA Risks (${summary?.total_high_risk_areas || 0})`, icon: Flame },
            { id: 'REGRESSION', label: `Regression (${summary?.total_regression_candidates || 0})`, icon: GitPullRequest },
            { id: 'AI_GENERATOR', label: 'AI Test Generator', icon: Sparkles },
          ].map((tab) => {
            const Icon = tab.icon;
            const isSelected = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-semibold transition-all ${
                  isSelected
                    ? 'bg-purple-500 text-white shadow-sm font-bold'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* OVERVIEW TAB */}
      {activeTab === 'OVERVIEW' && (
        <div className="space-y-6">
          {/* Summary Metric Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Req Coverage</span>
              <div className="text-2xl font-black text-emerald-400 font-mono">
                {summary?.requirement_coverage_pct.toFixed(0)}%
              </div>
              <p className="text-[11px] text-slate-400">
                {summary?.tested_requirements} / {summary?.total_requirements} requirements tested
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Branch Est. Coverage</span>
              <div className="text-2xl font-black text-cyan-400 font-mono">
                {summary?.branch_coverage_estimate_pct.toFixed(0)}%
              </div>
              <p className="text-[11px] text-slate-500 font-mono">
                {summary?.coverage_type}
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Discovered Test Gaps</span>
              <div className="text-2xl font-black text-amber-400 font-mono">
                {summary?.total_gaps}
              </div>
              <p className="text-[11px] text-slate-400">
                Actionable test coverage gaps
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">High Risk Areas</span>
              <div className="text-2xl font-black text-rose-400 font-mono">
                {summary?.total_high_risk_areas}
              </div>
              <p className="text-[11px] text-slate-400">
                Critical & High risk code entities
              </p>
            </div>
          </div>

          {/* Quick Gaps Overview */}
          <div className="p-5 rounded-2xl bg-slate-950 border border-slate-800 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                Priority Test Gaps Discovered ({gaps.length})
              </h3>
              <button
                onClick={() => setActiveTab('TEST_GAPS')}
                className="text-xs text-purple-400 hover:underline font-semibold flex items-center gap-1"
              >
                View All Gaps <ChevronRight className="w-3 h-3" />
              </button>
            </div>

            <div className="space-y-2">
              {gaps.slice(0, 3).map((g) => (
                <div key={g.id} className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 flex items-start justify-between gap-3 text-xs">
                  <div>
                    <div className="flex items-center gap-2 font-bold text-slate-200">
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/20 text-amber-400 border border-amber-500/30">
                        {g.gap_type}
                      </span>
                      {g.title}
                    </div>
                    <p className="text-slate-400 mt-1">{g.description}</p>
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-950 text-slate-400 border border-slate-800">
                    Sev: {g.severity}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* REQUIREMENTS TAB */}
      {activeTab === 'REQUIREMENTS' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Requirement Catalog & Traceability Links ({reqs.length})
          </h3>
          <div className="space-y-2 font-sans">
            {reqs.map((r) => (
              <div key={r.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <div className="flex items-center gap-2">
                    <FileCheck className="w-4 h-4 text-purple-400" />
                    <span className="font-bold text-white text-sm">{r.title}</span>
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-500/20 text-purple-400 border border-purple-500/30">
                    Source: {r.source_type}
                  </span>
                </div>
                <p className="text-slate-300">{r.description}</p>
                {r.acceptance_criteria && r.acceptance_criteria.length > 0 && (
                  <div className="pt-2 border-t border-slate-900 font-mono text-[11px] text-slate-400 space-y-1">
                    <span className="text-slate-500 font-bold">Acceptance Criteria:</span>
                    {r.acceptance_criteria.map((ac, idx) => (
                      <div key={idx} className="flex items-center gap-2">
                        <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                        <span>{ac}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TEST GAPS TAB */}
      {activeTab === 'TEST_GAPS' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Discovered Test Coverage Gaps ({gaps.length})
          </h3>
          <div className="space-y-3">
            {gaps.map((g) => (
              <div key={g.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <span className="font-bold text-amber-400 text-sm flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4" />
                    {g.title}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30 font-mono">
                    {g.gap_type}
                  </span>
                </div>
                <p className="text-slate-300">{g.description}</p>
                <div className="p-3 rounded-lg bg-slate-900/80 border border-slate-800 text-slate-300 space-y-1">
                  <span className="font-bold text-purple-400">💡 Recommended Test Scenario:</span>
                  <p>{g.recommended_scenario}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* RISKS TAB */}
      {activeTab === 'RISKS' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            QA Risk Heatmap ({risks.length})
          </h3>
          <div className="space-y-2">
            {risks.map((rk) => (
              <div key={rk.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-200 text-sm font-mono">{rk.entity_name}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-slate-400 font-mono">Score: <strong className="text-rose-400">{rk.risk_score.toFixed(1)}/100</strong></span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-950 text-rose-400 border border-rose-500/30">
                      {rk.risk_level}
                    </span>
                  </div>
                </div>
                <p className="text-slate-400">{rk.explanation}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* REGRESSION TAB */}
      {activeTab === 'REGRESSION' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Regression Impact & Candidate Suites ({regressions.length})
          </h3>
          <div className="space-y-3">
            {regressions.map((reg) => (
              <div key={reg.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-cyan-400 text-sm font-mono">Changed: `{reg.changed_entity}`</span>
                  <span className="px-2 py-0.5 rounded font-bold bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 font-mono">
                    Priority: {reg.priority}
                  </span>
                </div>
                <p className="text-slate-300">{reg.reason}</p>
                <div className="flex items-center gap-2 text-slate-400 font-mono flex-wrap">
                  <span className="text-slate-500 font-bold">Affected Callers:</span>
                  {reg.affected_entities.map((e, idx) => (
                    <span key={idx} className="px-2 py-0.5 bg-slate-900 border border-slate-800 rounded text-slate-300">
                      {e}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* AI GENERATOR TAB */}
      {activeTab === 'AI_GENERATOR' && (
        <div className="space-y-4">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-purple-400" />
            AI Draft Test Scenario Generator
          </h3>

          <form onSubmit={handleGenerateScenario} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3">
            <div>
              <label className="block text-xs font-bold text-slate-300 mb-1">Target Symbol / Function Name</label>
              <input
                type="text"
                value={genTarget}
                onChange={(e) => setGenTarget(e.target.value)}
                placeholder="e.g. processPayment or ASTParseStage"
                className="w-full bg-slate-900 border border-slate-800 rounded-lg p-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-300 mb-1">Requirement Title (Optional)</label>
              <input
                type="text"
                value={genReqTitle}
                onChange={(e) => setGenReqTitle(e.target.value)}
                placeholder="e.g. Payment Validation Contract"
                className="w-full bg-slate-900 border border-slate-800 rounded-lg p-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500"
              />
            </div>
            <button
              type="submit"
              disabled={genLoading || !genTarget.trim()}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-purple-500 to-indigo-600 text-white disabled:opacity-50"
            >
              {genLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
              Generate Draft Scenario
            </button>
          </form>

          {genResult && (
            <div className="p-5 rounded-2xl bg-slate-950 border border-purple-500/40 space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-bold text-purple-400 text-sm">{genResult.title}</span>
                <span className="px-2 py-0.5 rounded font-bold bg-purple-500/20 text-purple-400 border border-purple-500/30">
                  Status: {genResult.status} (Human Review Required)
                </span>
              </div>
              <p className="text-slate-300">{genResult.description}</p>
              <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 space-y-1 font-mono">
                <span className="text-cyan-400 font-bold">Trigger:</span> {genResult.trigger}<br />
                <span className="text-emerald-400 font-bold">Expected Oracle:</span> {genResult.expected_behavior}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
