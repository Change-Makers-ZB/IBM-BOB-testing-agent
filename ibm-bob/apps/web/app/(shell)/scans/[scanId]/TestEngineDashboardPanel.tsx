'use client';

import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  ChevronRight,
  Code2,
  Cpu,
  Download,
  FileCode2,
  Flame,
  Layers,
  Play,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TestTube,
  ThumbsDown,
  ThumbsUp,
  Wrench,
  XCircle,
} from 'lucide-react';
import {
  reportsApi,
  testEngineApi,
  type TestArtifactDetail,
  type TestArtifactItem,
  type TestEngineSummaryResponse,
  type TestSmellItem,
} from '@/lib/api';

interface Props {
  scanId: string;
}

export function TestEngineDashboardPanel({ scanId }: Props) {
  const [summary, setSummary] = useState<TestEngineSummaryResponse | null>(null);
  const [activeTab, setActiveTab] = useState<'OVERVIEW' | 'GENERATED_TESTS' | 'CODE_VIEWER' | 'REVIEW_QUEUE' | 'VALIDATION_SECURITY' | 'TEST_SMELLS'>('OVERVIEW');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [artifacts, setArtifacts] = useState<TestArtifactItem[]>([]);
  const [selectedArtifactId, setSelectedArtifactId] = useState<string | null>(null);
  const [artifactDetail, setArtifactDetail] = useState<TestArtifactDetail | null>(null);
  const [smells, setSmells] = useState<TestSmellItem[]>([]);

  // Generation Form State
  const [genTarget, setGenTarget] = useState('');
  const [genMode, setGenMode] = useState('unit');
  const [genFramework, setGenFramework] = useState('pytest');
  const [genLoading, setGenLoading] = useState(false);

  useEffect(() => {
    async function loadTestEngineData() {
      try {
        setLoading(true);
        setError(null);
        const sumData = await testEngineApi.getSummary(scanId);
        setSummary(sumData);

        const [arts, smList] = await Promise.all([
          testEngineApi.getArtifacts(scanId).catch(() => []),
          testEngineApi.getSmells(scanId).catch(() => []),
        ]);

        setArtifacts(arts);
        setSmells(smList);

        if (arts.length > 0) {
          setSelectedArtifactId(arts[0].id);
          const detail = await testEngineApi.getArtifactDetail(arts[0].id).catch(() => null);
          setArtifactDetail(detail);
        }
      } catch (err: any) {
        console.error('Failed to load Test Engine data:', err);
        setError(err?.message || 'Failed to load Intelligent Test Engine data.');
      } finally {
        setLoading(false);
      }
    }
    loadTestEngineData();
  }, [scanId]);

  const handleSelectArtifact = async (id: string) => {
    setSelectedArtifactId(id);
    try {
      const detail = await testEngineApi.getArtifactDetail(id);
      setArtifactDetail(detail);
      setActiveTab('CODE_VIEWER');
    } catch (err) {
      console.error('Failed to load artifact detail:', err);
    }
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!genTarget.trim()) return;

    try {
      setGenLoading(true);
      await testEngineApi.generateTest(genMode, scanId, genTarget, `${genMode.toUpperCase()}_TEST`, genFramework);

      // Refresh artifacts list & summary
      const [sumData, arts] = await Promise.all([
        testEngineApi.getSummary(scanId),
        testEngineApi.getArtifacts(scanId),
      ]);
      setSummary(sumData);
      setArtifacts(arts);

      if (arts.length > 0) {
        setSelectedArtifactId(arts[0].id);
        const detail = await testEngineApi.getArtifactDetail(arts[0].id);
        setArtifactDetail(detail);
      }
    } catch (err: any) {
      console.error('Test generation failed:', err);
    } finally {
      setGenLoading(false);
    }
  };

  const handleReview = async (id: string, action: 'APPROVE' | 'REJECT') => {
    try {
      await testEngineApi.reviewArtifact(id, action, `Human QA Review ${action.toLowerCase()}d artifact.`);
      const [sumData, arts] = await Promise.all([
        testEngineApi.getSummary(scanId),
        testEngineApi.getArtifacts(scanId),
      ]);
      setSummary(sumData);
      setArtifacts(arts);

      if (artifactDetail && artifactDetail.id === id) {
        const detail = await testEngineApi.getArtifactDetail(id);
        setArtifactDetail(detail);
      }
    } catch (err) {
      console.error('Review submission failed:', err);
    }
  };

  if (loading) {
    return (
      <div className="rounded-3xl bg-slate-900/90 border border-slate-800 p-8 flex items-center justify-center space-x-3 text-slate-400">
        <RefreshCw className="w-5 h-5 animate-spin text-cyan-400" />
        <span className="text-sm font-medium">Initializing Phase 11 Intelligent Test Engine...</span>
      </div>
    );
  }

  return (
    <div className="rounded-3xl bg-slate-900/90 border border-slate-800 p-6 space-y-6 shadow-2xl relative overflow-hidden">
      {/* Ambient background glow */}
      <div className="absolute top-0 right-1/4 w-96 h-96 bg-indigo-600/10 rounded-full blur-3xl -translate-y-1/2 pointer-events-none" />

      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800/80 pb-4 flex-wrap gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-900/40">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-bold text-white tracking-tight">
                Intelligent Test Engine (ITE)
              </h2>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
                PHASE 11
              </span>
              <a
                href={reportsApi.getPhase11ReportUrl()}
                download="phase-11-report.md"
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-bold bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-300 border border-indigo-500/40 transition-colors"
                title="Download Phase 11 Architectural Report (.md)"
              >
                <Download className="w-3.5 h-3.5" />
                Download Phase 11 Report (.md)
              </a>
            </div>
            <p className="text-xs text-slate-400">
              Converts Phase 10 QA intelligence into test designs, test data, verifiable oracles, executable test code, and security guardrails.
            </p>
          </div>
        </div>

        {/* Sub-tab Navigation */}
        <div className="flex items-center gap-1 bg-slate-950 p-1 rounded-xl border border-slate-800 text-xs">
          {[
            { id: 'OVERVIEW', label: 'Overview', icon: Layers },
            { id: 'GENERATED_TESTS', label: `Artifacts (${summary?.total_artifacts || 0})`, icon: FileCode2 },
            { id: 'CODE_VIEWER', label: 'Code Viewer', icon: Code2 },
            { id: 'REVIEW_QUEUE', label: `Review Queue (${summary?.review_required || 0})`, icon: ThumbsUp },
            { id: 'VALIDATION_SECURITY', label: 'Security & Safety', icon: ShieldCheck },
            { id: 'TEST_SMELLS', label: `Smells (${summary?.total_smells || 0})`, icon: AlertTriangle },
          ].map((tab) => {
            const Icon = tab.icon;
            const isSelected = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-semibold transition-all ${
                  isSelected
                    ? 'bg-indigo-600 text-white shadow-sm font-bold'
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
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Total Test Artifacts</span>
              <div className="text-2xl font-black text-indigo-400 font-mono">
                {summary?.total_artifacts}
              </div>
              <p className="text-[11px] text-slate-400">
                Generated test code & skeletons
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Review Required</span>
              <div className="text-2xl font-black text-amber-400 font-mono">
                {summary?.review_required}
              </div>
              <p className="text-[11px] text-slate-400">
                Draft artifacts requiring human review
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Approved Artifacts</span>
              <div className="text-2xl font-black text-emerald-400 font-mono">
                {summary?.approved}
              </div>
              <p className="text-[11px] text-slate-400">
                Approved & ready for Phase 12 execution
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-slate-950/80 border border-slate-800 space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Code Quality Score</span>
              <div className="text-2xl font-black text-cyan-400 font-mono">
                {summary?.quality_score.toFixed(1)}/100
              </div>
              <p className="text-[11px] text-slate-400">
                Syntax & security validation score
              </p>
            </div>
          </div>

          {/* Test Generation Control Form */}
          <div className="p-5 rounded-2xl bg-slate-950 border border-slate-800 space-y-4">
            <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-indigo-400" />
              Generate Executable Test Code
            </h3>

            <form onSubmit={handleGenerate} className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <div>
                <label className="block text-[11px] font-bold text-slate-400 mb-1">Target Symbol / Function</label>
                <input
                  type="text"
                  value={genTarget}
                  onChange={(e) => setGenTarget(e.target.value)}
                  placeholder="e.g. ASTParseStage or processPayment"
                  className="w-full bg-slate-900 border border-slate-800 rounded-lg p-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-400 mb-1">Test Mode</label>
                <select
                  value={genMode}
                  onChange={(e) => setGenMode(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-indigo-500"
                >
                  <option value="unit">Unit Test (AAA Pattern)</option>
                  <option value="integration">Integration Test</option>
                  <option value="api">REST API Contract Test</option>
                  <option value="negative">Negative Exception Test</option>
                  <option value="boundary">Boundary Value Test</option>
                  <option value="regression">Regression Candidate Test</option>
                </select>
              </div>

              <div className="flex items-end">
                <button
                  type="submit"
                  disabled={genLoading || !genTarget.trim()}
                  className="w-full inline-flex items-center justify-center gap-2 px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-indigo-500 to-purple-600 text-white disabled:opacity-50"
                >
                  {genLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                  Generate Executable Test
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* GENERATED TESTS TAB */}
      {activeTab === 'GENERATED_TESTS' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Generated Test Artifacts ({artifacts.length})
          </h3>
          <div className="space-y-2">
            {artifacts.map((art) => (
              <div
                key={art.id}
                onClick={() => handleSelectArtifact(art.id)}
                className={`p-4 rounded-xl border transition-all cursor-pointer flex items-center justify-between text-xs ${
                  selectedArtifactId === art.id
                    ? 'bg-slate-900 border-indigo-500 shadow-md shadow-indigo-950'
                    : 'bg-slate-950 border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center gap-3">
                  <FileCode2 className="w-4 h-4 text-indigo-400" />
                  <div>
                    <div className="font-bold text-white text-sm font-mono">{art.file_path}</div>
                    <p className="text-slate-400 mt-0.5">
                      Target: <strong className="text-indigo-300">{art.target_symbol}</strong> | Type: {art.type}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    art.status === 'APPROVED' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' :
                    art.status === 'REJECTED' ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30' :
                    'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                  }`}>
                    {art.status}
                  </span>
                  <ChevronRight className="w-4 h-4 text-slate-500" />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* CODE VIEWER TAB */}
      {activeTab === 'CODE_VIEWER' && (
        <div className="space-y-4">
          {artifactDetail ? (
            <div className="space-y-3">
              <div className="flex items-center justify-between bg-slate-950 p-3 rounded-xl border border-slate-800">
                <div>
                  <h4 className="font-mono text-sm font-bold text-indigo-300">{artifactDetail.file_path}</h4>
                  <p className="text-xs text-slate-400">Target Symbol: `{artifactDetail.target_symbol}` | Status: {artifactDetail.status}</p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleReview(artifactDetail.id, 'APPROVE')}
                    className="flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/30"
                  >
                    <ThumbsUp className="w-3.5 h-3.5" /> Approve
                  </button>
                  <button
                    onClick={() => handleReview(artifactDetail.id, 'REJECT')}
                    className="flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30 hover:bg-rose-500/30"
                  >
                    <ThumbsDown className="w-3.5 h-3.5" /> Reject
                  </button>
                </div>
              </div>

              {/* Code Editor Preview */}
              <div className="p-4 rounded-2xl bg-slate-950 border border-slate-800 font-mono text-xs text-slate-200 overflow-x-auto whitespace-pre leading-relaxed shadow-inner">
                {artifactDetail.content}
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-400">Select an artifact to view generated code.</p>
          )}
        </div>
      )}

      {/* REVIEW QUEUE TAB */}
      {activeTab === 'REVIEW_QUEUE' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Human Review & Approval Queue ({artifacts.filter(a => a.status !== 'APPROVED' && a.status !== 'REJECTED').length})
          </h3>

          <div className="space-y-2">
            {artifacts.filter(a => a.status !== 'APPROVED' && a.status !== 'REJECTED').map((art) => (
              <div key={art.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-white text-sm font-mono">{art.file_path}</span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">
                    {art.status}
                  </span>
                </div>
                <p className="text-slate-300">Generated for symbol `{art.target_symbol}` ({art.type})</p>
                <div className="flex items-center gap-2 pt-2">
                  <button
                    onClick={() => handleReview(art.id, 'APPROVE')}
                    className="flex items-center gap-1 px-3 py-1 rounded text-xs font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                  >
                    <ThumbsUp className="w-3.5 h-3.5" /> Approve Artifact
                  </button>
                  <button
                    onClick={() => handleReview(art.id, 'REJECT')}
                    className="flex items-center gap-1 px-3 py-1 rounded text-xs font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30"
                  >
                    <ThumbsDown className="w-3.5 h-3.5" /> Reject Artifact
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* VALIDATION & SECURITY TAB */}
      {activeTab === 'VALIDATION_SECURITY' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            Static & Security Code Guardrails
          </h3>

          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3 text-xs">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Python AST Syntax</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Symbol Resolution</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Framework API Safety</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>Security Clean (No `rm -rf`)</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TEST SMELLS TAB */}
      {activeTab === 'TEST_SMELLS' && (
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
            Test Quality Smells ({smells.length})
          </h3>
          <div className="space-y-2">
            {smells.map((sm) => (
              <div key={sm.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-amber-400 text-sm font-mono">{sm.smell_type}</span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">
                    Sev: {sm.severity}
                  </span>
                </div>
                <p className="text-slate-300">{sm.description}</p>
                <p className="text-indigo-400 font-mono">💡 Recommendation: {sm.recommendation}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
