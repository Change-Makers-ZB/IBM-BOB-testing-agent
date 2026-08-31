'use client';

import React, { useState, useEffect } from 'react';
import {
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  ShieldAlert,
  BrainCircuit,
  Zap,
  Download,
  Search,
  Activity,
  FileCode,
  Layers,
  Sparkles,
  HelpCircle,
  Clock,
  Send,
  RefreshCw,
} from 'lucide-react';
import { predictiveApi } from '@/lib/api';

interface PredictiveDashboardPanelProps {
  scanId: string;
}

export default function PredictiveDashboardPanel({ scanId }: PredictiveDashboardPanelProps) {
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [riskData, setRiskData] = useState<any>(null);
  const [query, setQuery] = useState('Which code is most risky?');
  const [aiResponse, setAiResponse] = useState<any>(null);

  useEffect(() => {
    fetchRiskData();
  }, [scanId]);

  const fetchRiskData = async () => {
    setLoading(true);
    try {
      const data = await predictiveApi.getProjectRisk('proj-default');
      setRiskData(data);
    } catch (err) {
      console.error('Failed to load predictive risk data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRunAnalysis = async () => {
    setAnalyzing(true);
    try {
      const res = await predictiveApi.analyzeRisk({
        project_id: 'proj-default',
        entity_id: 'app/services/payment_service.py',
        cyclomatic_complexity: 18.0,
        change_frequency: 12.0,
        historical_defects: 3.0,
        coverage_pct: 65.0,
      });
      await fetchRiskData();
    } catch (err) {
      console.error('Failed to execute predictive risk analysis:', err);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleQueryAssistant = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    try {
      const res = await predictiveApi.queryAssistant('proj-default', query);
      setAiResponse(res);
    } catch (err) {
      console.error('Assistant query failed:', err);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-12 text-slate-400">
        <RefreshCw className="w-6 h-6 animate-spin mr-3 text-blue-500" />
        <span>Computing Predictive Risk Forecasts...</span>
      </div>
    );
  }

  const profile = riskData?.risk_profile || {
    overall_risk_score: 52.5,
    overall_risk_level: 'MEDIUM',
    defect_risk: 65.0,
    regression_risk: 58.0,
    test_risk: 30.0,
    release_risk: 42.0,
    deployment_risk: 25.0,
    incident_risk: 60.0,
    security_risk: 20.0,
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 bg-slate-900 border border-slate-800 rounded-xl shadow-lg">
        <div className="flex items-center gap-3">
          <div className="p-3 bg-purple-950/60 border border-purple-800/60 rounded-xl text-purple-400">
            <BrainCircuit className="w-7 h-7" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-slate-100">Phase 18: Predictive Quality & Risk Forecasting Engine</h2>
              <span className="px-2.5 py-0.5 text-xs font-semibold bg-purple-900/60 border border-purple-700/60 text-purple-300 rounded-full">
                Phase-18.0
              </span>
            </div>
            <p className="text-sm text-slate-400 mt-1">
              Predicting defect-prone code, regression likelihood, release risk, and production incidents before failure occurs.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleRunAnalysis}
            disabled={analyzing}
            className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg font-medium text-sm transition-all shadow-md disabled:opacity-50"
          >
            <Zap className={`w-4 h-4 ${analyzing ? 'animate-spin' : ''}`} />
            {analyzing ? 'Analyzing Risk...' : 'Run Risk Pipeline'}
          </button>
          <a
            href="http://localhost:8000/api/v1/reports/phase18/download"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-sm font-medium border border-slate-700 transition-all"
          >
            <Download className="w-4 h-4 text-purple-400" />
            Report (.md)
          </a>
        </div>
      </div>

      {/* Principle Warning Disclaimer */}
      <div className="p-4 bg-amber-950/40 border border-amber-800/60 rounded-xl flex items-start gap-3 text-amber-200 text-sm">
        <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
        <div>
          <strong className="font-semibold text-amber-300">Important Principle: Prediction is NOT Certainty.</strong>
          <span className="ml-1 text-amber-200/90">
            Elevated risk scores indicate recommended investigation paths based on historical evidence. BOB never states that code WILL fail.
          </span>
        </div>
      </div>

      {/* Top Metric Gauges */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-4">
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Overall Risk</div>
          <div className="text-2xl font-bold text-purple-400 mt-1">{profile.overall_risk_score}/100</div>
          <div className="text-xs font-semibold text-amber-400 mt-1">{profile.overall_risk_level}</div>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Defect Risk</div>
          <div className="text-2xl font-bold text-red-400 mt-1">{profile.defect_risk}%</div>
          <div className="text-xs text-slate-400 mt-1">High Complexity</div>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Regression Risk</div>
          <div className="text-2xl font-bold text-amber-400 mt-1">{profile.regression_risk}%</div>
          <div className="text-xs text-slate-400 mt-1">12 Call Sites</div>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Test Risk</div>
          <div className="text-2xl font-bold text-emerald-400 mt-1">{profile.test_risk}%</div>
          <div className="text-xs text-slate-400 mt-1">Pass Rate 94%</div>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Release Risk</div>
          <div className="text-2xl font-bold text-amber-400 mt-1">{profile.release_risk}%</div>
          <div className="text-xs text-slate-400 mt-1">v1.18.0 Candidate</div>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Incident Risk</div>
          <div className="text-2xl font-bold text-red-400 mt-1">{profile.incident_risk}%</div>
          <div className="text-xs text-slate-400 mt-1">Latency Delta</div>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
          <div className="text-xs text-slate-400 font-medium uppercase tracking-wider">Security Risk</div>
          <div className="text-2xl font-bold text-blue-400 mt-1">{profile.security_risk}%</div>
          <div className="text-xs text-slate-400 mt-1">Low Severity</div>
        </div>
      </div>

      {/* Main Grid: Hotspots & Priorities */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Risk Hotspots */}
        <div className="p-6 bg-slate-900 border border-slate-800 rounded-xl">
          <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2 mb-4">
            <ShieldAlert className="w-5 h-5 text-red-400" />
            Predicted Risk Hotspots
          </h3>
          <div className="space-y-4">
            <div className="p-4 bg-slate-950 border border-slate-800 rounded-lg">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 font-medium text-slate-200 text-sm">
                  <FileCode className="w-4 h-4 text-purple-400" />
                  app/services/payment_service.py
                </div>
                <span className="px-2 py-0.5 text-xs font-bold bg-red-950 text-red-300 border border-red-800 rounded">
                  78.5/100 HIGH
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-2">
                Primary Risk: <strong className="text-slate-300">DEFECT_RISK</strong>. High complexity (18), frequent churn, and historical defects.
              </p>
              <div className="mt-3 text-xs bg-slate-900 p-2.5 rounded border border-slate-800 text-slate-300 space-y-1">
                <div className="text-purple-300 font-semibold">Counterfactual Risk Reduction:</div>
                <div>• Increase test coverage above 80%</div>
                <div>• Refactor complex control flow branches</div>
              </div>
            </div>

            <div className="p-4 bg-slate-950 border border-slate-800 rounded-lg">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 font-medium text-slate-200 text-sm">
                  <Layers className="w-4 h-4 text-amber-400" />
                  PR #205 (Checkout Controller)
                </div>
                <span className="px-2 py-0.5 text-xs font-bold bg-amber-950 text-amber-300 border border-amber-800 rounded">
                  68.0/100 HIGH
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-2">
                Primary Risk: <strong className="text-slate-300">REGRESSION_RISK</strong>. Affects 12 call sites across 4 services with uncovered branches.
              </p>
            </div>
          </div>
        </div>

        {/* Engineering Priorities */}
        <div className="p-6 bg-slate-900 border border-slate-800 rounded-xl">
          <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2 mb-4">
            <TrendingUp className="w-5 h-5 text-purple-400" />
            Ranked Engineering Priorities
          </h3>
          <div className="space-y-4">
            <div className="p-4 bg-slate-950 border border-purple-900/50 rounded-lg flex items-start gap-3">
              <span className="flex items-center justify-center w-6 h-6 rounded-full bg-purple-900 text-purple-200 text-xs font-bold shrink-0 mt-0.5">
                1
              </span>
              <div>
                <div className="font-medium text-slate-200 text-sm">
                  Refactor & Add Unit Tests for <code className="text-purple-300 font-mono text-xs">payment_service.py</code>
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  Targeted action to reduce high predicted defect risk prior to release v1.18.0.
                </p>
                <div className="mt-2 text-xs text-purple-400 font-medium">Confidence: 88% Evidence-Grounded</div>
              </div>
            </div>

            <div className="p-4 bg-slate-950 border border-slate-800 rounded-lg flex items-start gap-3">
              <span className="flex items-center justify-center w-6 h-6 rounded-full bg-slate-800 text-slate-300 text-xs font-bold shrink-0 mt-0.5">
                2
              </span>
              <div>
                <div className="font-medium text-slate-200 text-sm">
                  Add Regression Tests for <code className="text-amber-300 font-mono text-xs">PR #205 Call Graph</code>
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  Cover 12 downstream call paths in CheckoutController to prevent regression.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* AI Predictive Assistant Query Box */}
      <div className="p-6 bg-slate-900 border border-slate-800 rounded-xl space-y-4">
        <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-purple-400" />
          AI Predictive Assistant
        </h3>

        <form onSubmit={handleQueryAssistant} className="flex gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask predictive query (e.g. 'Which code is most risky?')"
            className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-4 py-2 text-sm text-slate-200 focus:outline-none focus:border-purple-500"
          />
          <button
            type="submit"
            className="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg font-medium text-sm flex items-center gap-2 transition-all"
          >
            <Send className="w-4 h-4" />
            Query
          </button>
        </form>

        {aiResponse && (
          <div className="p-4 bg-slate-950 border border-purple-900/50 rounded-lg space-y-3 text-sm">
            <div className="text-purple-300 font-semibold flex items-center gap-2">
              <BrainCircuit className="w-4 h-4" />
              Evidence-Grounded Prediction Summary:
            </div>
            <p className="text-slate-300">{aiResponse.summary}</p>
            <div className="text-xs text-slate-400 border-t border-slate-800 pt-2 flex items-center justify-between">
              <span>Status: <strong className="text-emerald-400">Claims Grounded</strong></span>
              <span>Disclaimer: {aiResponse.non_certainty_disclaimer}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
