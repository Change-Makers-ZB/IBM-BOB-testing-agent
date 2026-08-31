'use client';

import React, { useState, useEffect } from 'react';
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Database,
  Flame,
  GitPullRequest,
  Layers,
  RefreshCw,
  Search,
  ShieldAlert,
  Terminal,
  Zap,
  Server,
  Network,
  Bot,
  FileText,
} from 'lucide-react';
import { runtimeApi } from '@/lib/api';

interface Props {
  scanId: string;
}

export default function RuntimeDashboardPanel({ scanId }: Props) {
  const [health, setHealth] = useState<any>(null);
  const [services, setServices] = useState<any[]>([]);
  const [anomalies, setAnomalies] = useState<any[]>([]);
  const [incidents, setIncidents] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'anomalies' | 'incidents' | 'topology' | 'assistant'>('overview');

  // AI Assistant state
  const [assistantQuery, setAssistantQuery] = useState<string>('What is the root cause of the current incident?');
  const [assistantResponse, setAssistantResponse] = useState<any>(null);
  const [assistantLoading, setAssistantLoading] = useState<boolean>(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      // Execute anomaly detection pipeline for demo scan
      const pipelineRes = await runtimeApi.detectAnomalies({
        project_id: 'proj-default',
        service: 'api-gateway',
        environment: 'production',
        current_error_rate: 0.1,
        current_p95_ms: 42.5,
        current_cpu_pct: 25.0,
      });

      const h = await runtimeApi.getProjectHealth('proj-default');
      setHealth(h);

      const svcs = await runtimeApi.getServices('proj-default');
      setServices(svcs.services || []);

      const anomRes = await runtimeApi.getAnomalies('proj-default');
      setAnomalies(anomRes.anomalies || []);

      const incRes = await runtimeApi.getIncidents('proj-default');
      setIncidents(incRes.incidents || []);
    } catch (err) {
      console.error('Runtime API load error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [scanId]);

  const handleRunAssistant = async () => {
    setAssistantLoading(true);
    try {
      const incId = incidents.length > 0 ? incidents[0].id : 'inc-demo-1';
      const res = await runtimeApi.queryAssistant(incId, assistantQuery);
      setAssistantResponse(res);
    } catch (err) {
      console.error('Assistant error:', err);
    } finally {
      setAssistantLoading(false);
    }
  };

  const triggerSimulatedSpike = async () => {
    setLoading(true);
    try {
      await runtimeApi.detectAnomalies({
        project_id: 'proj-default',
        service: 'api-gateway',
        environment: 'production',
        current_error_rate: 6.8,
        current_p95_ms: 185.0,
        current_cpu_pct: 88.0,
        dependency_error: true,
        release_id: 'rel-v1.16.0',
      });
      await fetchData();
    } catch (err) {
      console.error('Simulated spike error:', err);
      setLoading(false);
    }
  };

  return (
    <div className="rounded-3xl bg-gradient-to-br from-[#0a0f1d] via-[#10192d] to-[#17233b] ring-1 ring-cyan-500/20 p-6 sm:p-8 shadow-2xl space-y-6">
      {/* ── Header Bar ────────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-cyan-500/20 pb-5">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-900/40">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-white tracking-tight">
                Phase 17: Production Observability & Runtime Intelligence
              </h2>
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-cyan-500/20 text-cyan-300 ring-1 ring-cyan-500/40">
                CQI / Runtime Engine
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Continuous Telemetry Ingestion · Baselines · Anomaly Detection · Incident Correlation · Post-Deployment Quality
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <button
            onClick={triggerSimulatedSpike}
            className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-rose-500/20 text-rose-300 hover:bg-rose-500/30 ring-1 ring-rose-500/40 transition-all flex items-center gap-1.5 cursor-pointer"
            title="Simulate production error spike and anomaly cluster"
          >
            <Flame className="w-3.5 h-3.5 text-rose-400" />
            Simulate Error Spike
          </button>
          <button
            onClick={fetchData}
            disabled={loading}
            className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-cyan-500/20 text-cyan-300 hover:bg-cyan-500/30 ring-1 ring-cyan-500/40 transition-all flex items-center gap-1.5 cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh Telemetry
          </button>
          <a
            href={`${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase17/download`}
            download="phase-17-report.md"
            className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-blue-600 text-white hover:bg-blue-500 transition-all flex items-center gap-1.5 shadow-lg shadow-blue-900/30 cursor-pointer"
          >
            <FileText className="w-3.5 h-3.5" />
            Download Phase 17 Report (.md)
          </a>
        </div>
      </div>

      {/* ── Key Metrics Grid ────────────────────────────────────────── */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="rounded-2xl bg-slate-900/80 ring-1 ring-white/10 p-4">
          <div className="text-xs font-medium text-slate-400 uppercase tracking-wider">System Status</div>
          <div className="flex items-center gap-2 mt-2">
            <span className={`w-3 h-3 rounded-full ${health?.health_status === 'HEALTHY' ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400 animate-ping'}`} />
            <span className="text-lg font-bold text-white">{health?.health_status || 'HEALTHY'}</span>
          </div>
        </div>

        <div className="rounded-2xl bg-slate-900/80 ring-1 ring-white/10 p-4">
          <div className="text-xs font-medium text-slate-400 uppercase tracking-wider">Availability SLO</div>
          <div className="text-lg font-bold text-emerald-400 mt-2 font-mono">
            {health?.overall_availability_pct ? `${health.overall_availability_pct.toFixed(2)}%` : '99.95%'}
          </div>
        </div>

        <div className="rounded-2xl bg-slate-900/80 ring-1 ring-white/10 p-4">
          <div className="text-xs font-medium text-slate-400 uppercase tracking-wider">Active Anomalies</div>
          <div className="text-lg font-bold text-amber-400 mt-2 font-mono">
            {anomalies.length}
          </div>
        </div>

        <div className="rounded-2xl bg-slate-900/80 ring-1 ring-white/10 p-4">
          <div className="text-xs font-medium text-slate-400 uppercase tracking-wider">Correlated Incidents</div>
          <div className="text-lg font-bold text-rose-400 mt-2 font-mono">
            {incidents.length}
          </div>
        </div>
      </div>

      {/* ── Navigation Tabs ─────────────────────────────────────────── */}
      <div className="flex items-center gap-2 border-b border-white/10 pb-3">
        {[
          { id: 'overview', label: 'Telemetry Baseline', icon: Activity },
          { id: 'anomalies', label: `Anomalies (${anomalies.length})`, icon: ShieldAlert },
          { id: 'incidents', label: `Incidents (${incidents.length})`, icon: Flame },
          { id: 'topology', label: 'Service Topology Graph', icon: Network },
          { id: 'assistant', label: 'AI Incident Analyst', icon: Bot },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-3.5 py-2 rounded-xl text-xs font-semibold transition-all flex items-center gap-1.5 cursor-pointer ${
                isActive
                  ? 'bg-cyan-500/20 text-cyan-300 ring-1 ring-cyan-500/40 shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* ── Tab Content ─────────────────────────────────────────────── */}
      {activeTab === 'overview' && (
        <div className="space-y-4">
          <div className="rounded-2xl bg-slate-900/90 ring-1 ring-white/10 p-5 space-y-4">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Zap className="w-4 h-4 text-cyan-400" />
              Rolling 15m Telemetry Baseline & SLO Error Budget
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 rounded-xl bg-white/5 ring-1 ring-white/10 space-y-1">
                <div className="text-xs text-slate-400">P95 Latency Target</div>
                <div className="text-xl font-bold text-white font-mono">42.5 ms</div>
                <div className="text-[11px] text-emerald-400">Normal (Baseline: 50.0 ms)</div>
              </div>

              <div className="p-4 rounded-xl bg-white/5 ring-1 ring-white/10 space-y-1">
                <div className="text-xs text-slate-400">Error Rate</div>
                <div className="text-xl font-bold text-white font-mono">0.10%</div>
                <div className="text-[11px] text-emerald-400">Within 0.5% Threshold</div>
              </div>

              <div className="p-4 rounded-xl bg-white/5 ring-1 ring-white/10 space-y-1">
                <div className="text-xs text-slate-400">Remaining Error Budget</div>
                <div className="text-xl font-bold text-cyan-400 font-mono">80.0%</div>
                <div className="text-[11px] text-cyan-300">Policy: WARN ON &lt; 20%</div>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'anomalies' && (
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            Detected Telemetry Anomalies
          </h3>
          {anomalies.length === 0 ? (
            <div className="p-6 rounded-2xl bg-slate-900/60 ring-1 ring-white/10 text-center text-slate-400 text-xs">
              No anomalies detected. All services operating within baseline parameters.
            </div>
          ) : (
            <div className="space-y-3">
              {anomalies.map((anom) => (
                <div key={anom.id} className="p-4 rounded-2xl bg-amber-950/20 ring-1 ring-amber-500/30 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-amber-300 flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4 text-amber-400" />
                      {anom.anomaly_type} — {anom.service}
                    </span>
                    <span className="text-[11px] font-mono text-amber-400/80 bg-amber-900/40 px-2 py-0.5 rounded">
                      Confidence: {anom.confidence}
                    </span>
                  </div>
                  <div className="text-xs text-slate-300 font-mono">
                    Baseline: {anom.baseline_value} | Observed: {anom.current_value}
                  </div>
                  <div className="text-[11px] text-slate-400 font-mono">
                    Fingerprint: {anom.fingerprint}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === 'incidents' && (
        <div className="space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Flame className="w-4 h-4 text-rose-400" />
            Correlated Production Incidents
          </h3>
          {incidents.length === 0 ? (
            <div className="p-6 rounded-2xl bg-slate-900/60 ring-1 ring-white/10 text-center text-slate-400 text-xs">
              Zero active incidents.
            </div>
          ) : (
            <div className="space-y-3">
              {incidents.map((inc) => (
                <div key={inc.id} className="p-4 rounded-2xl bg-rose-950/20 ring-1 ring-rose-500/30 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-rose-300 flex items-center gap-2">
                      <Flame className="w-4 h-4 text-rose-400" />
                      [{inc.severity}] {inc.title}
                    </span>
                    <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-rose-900/60 text-rose-200">
                      {inc.status}
                    </span>
                  </div>
                  <p className="text-xs text-slate-300">{inc.description}</p>
                  <div className="flex items-center gap-4 text-xs text-slate-400 font-mono flex-wrap">
                    <span>Likely Cause: <strong className="text-rose-300">{inc.likely_root_cause}</strong></span>
                    <span>Confidence: <strong className="text-white">{Math.round(inc.confidence * 100)}%</strong></span>
                    {inc.affected_release_id && <span>Release: <strong className="text-cyan-300">{inc.affected_release_id}</strong></span>}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === 'topology' && (
        <div className="p-6 rounded-2xl bg-slate-900/90 ring-1 ring-white/10 space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Network className="w-4 h-4 text-cyan-400" />
            Service Dependency Graph & Code Symbol Topology
          </h3>
          <div className="p-6 rounded-xl bg-slate-950/80 ring-1 ring-cyan-500/20 space-y-4 text-xs text-slate-300">
            <div className="flex items-center justify-center gap-6 flex-wrap">
              <div className="px-4 py-3 rounded-xl bg-cyan-950/60 border border-cyan-500/40 text-cyan-200 font-mono text-center">
                <Server className="w-4 h-4 mx-auto mb-1 text-cyan-400" />
                api-gateway (Service)
              </div>
              <span className="text-slate-500 font-bold">→</span>
              <div className="px-4 py-3 rounded-xl bg-blue-950/60 border border-blue-500/40 text-blue-200 font-mono text-center">
                <Server className="w-4 h-4 mx-auto mb-1 text-blue-400" />
                auth-service (Service)
              </div>
              <span className="text-slate-500 font-bold">→</span>
              <div className="px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/40 text-purple-200 font-mono text-center">
                <Database className="w-4 h-4 mx-auto mb-1 text-purple-400" />
                postgres-db (Database)
              </div>
            </div>
            <div className="text-center text-[11px] text-slate-400">
              Correlated with Phase 3 Symbol Graph & Phase 4 Call Graph (`Release Service.evaluate_readiness`)
            </div>
          </div>
        </div>
      )}

      {activeTab === 'assistant' && (
        <div className="p-6 rounded-2xl bg-slate-900/90 ring-1 ring-white/10 space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Bot className="w-4 h-4 text-cyan-400" />
            Claim-Validated AI Incident Analyst
          </h3>

          <div className="flex gap-2">
            <input
              type="text"
              value={assistantQuery}
              onChange={(e) => setAssistantQuery(e.target.value)}
              placeholder="Ask a question about current runtime incidents..."
              className="flex-1 bg-slate-950 text-white text-xs px-3.5 py-2.5 rounded-xl border border-white/10 focus:outline-none focus:border-cyan-500"
            />
            <button
              onClick={handleRunAssistant}
              disabled={assistantLoading}
              className="px-4 py-2.5 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold rounded-xl transition-all cursor-pointer"
            >
              {assistantLoading ? 'Analyzing...' : 'Ask Analyst'}
            </button>
          </div>

          {assistantResponse && (
            <div className="p-4 rounded-xl bg-cyan-950/30 border border-cyan-500/30 space-y-3 text-xs">
              <div className="flex items-center justify-between text-cyan-300 font-bold">
                <span>AI Incident Assessment</span>
                <span className="text-[10px] bg-cyan-900/60 px-2 py-0.5 rounded font-mono">
                  {assistantResponse.confidence}
                </span>
              </div>
              <p className="text-slate-200">{assistantResponse.summary}</p>
              {assistantResponse.potential_mitigation && (
                <div className="p-3 rounded-lg bg-amber-950/40 border border-amber-500/30 text-amber-200">
                  <strong>Recommended Mitigation:</strong> {assistantResponse.potential_mitigation}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
