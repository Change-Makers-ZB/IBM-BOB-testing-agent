'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { projectsApi, scansApi } from '@/lib/api';
import {
  FolderGit2,
  GitBranch,
  Activity,
  Zap,
  Code2,
  FileCode,
  ShieldAlert,
  Brain,
  Network,
  Cpu,
  BarChart3,
  Sparkles,
  ChevronDown,
  ChevronUp,
  CheckCircle2,
  Play,
  ArrowRight,
  Clock,
  Database,
  Layers,
  Lock,
} from 'lucide-react';
import { formatDate, formatNumber, formatBytes, languageColor, statusColor, cn } from '@/lib/utils';
import CreateProjectModal from '../projects/CreateProjectModal';

interface Props {
  projects: any[];
  totalProjects: number;
  scans: any[];
  totalScans: number;
  latestManifest: any;
  error?: string | null;
}

// 18 Phases Architecture Roadmap Definition
const ROADMAP_PHASES = [
  { id: 0, title: 'Phase 0 — Engineering Foundation', desc: 'Core architecture, DB schemas, FastAPI backend & Next.js UI foundation.', status: 'completed' },
  { id: 1, title: 'Phase 1 — Repository Ingestion & Language Detection', desc: 'Safe directory walking, file classification, line counting & multi-language detection.', status: 'active' },
  { id: 2, title: 'Phase 2 — AST / CST Code Parsing', desc: 'Abstract Syntax Tree construction across Python, TypeScript, Java & C++.', status: 'upcoming' },
  { id: 3, title: 'Phase 3 — Symbol & Dependency Analysis', desc: 'Import mapping, class definitions, function signatures & cross-module references.', status: 'upcoming' },
  { id: 4, title: 'Phase 4 — Control Flow Graph (CFG)', desc: 'Branching logic, execution paths, loop detection & cyclomatic complexity mapping.', status: 'upcoming' },
  { id: 5, title: 'Phase 5 — Data Flow Analysis (DFA)', desc: 'Taint tracking, variable scope analysis & value propagation paths.', status: 'upcoming' },
  { id: 6, title: 'Phase 6 — Call Graph & Code Knowledge Graph', desc: 'Graph DB persistence of inter-procedural call graphs & system dependencies.', status: 'upcoming' },
  { id: 7, title: 'Phase 7 — Logic & Risk Detection Engine', desc: 'Static bug detection, unhandled exceptions, dead code & architectural anti-patterns.', status: 'upcoming' },
  { id: 8, title: 'Phase 8 — AI Reasoning Engine', desc: 'LLM-powered code reasoning, logic verification & semantic function analysis.', status: 'upcoming' },
  { id: 9, title: 'Phase 9 — RAG & Graph-RAG Engine', desc: 'Hybrid vector + knowledge graph retrieval for codebase question-answering.', status: 'upcoming' },
  { id: 10, title: 'Phase 10 — Test-Case Intelligence', desc: 'Automated test gap analysis, test suite generation & mutation testing.', status: 'upcoming' },
  { id: 11, title: 'Phase 11 — Runtime Analysis', desc: 'Dynamic tracer, execution profiler & memory leak detection.', status: 'upcoming' },
  { id: 12, title: 'Phase 12 — Security Intelligence', desc: 'Vulnerability scanning, secret detection & OWASP risk assessment.', status: 'upcoming' },
  { id: 13, title: 'Phase 13 — Full QA Intelligence', desc: 'End-to-end quality scoring, regression risk index & release readiness gates.', status: 'upcoming' },
  { id: 14, title: 'Phase 14 — Dashboard & Advanced UX', desc: 'Interactive 3D graph visualizer, real-time telemetry & executive reports.', status: 'upcoming' },
  { id: 15, title: 'Phase 15 — Distributed Scanning Engine', desc: 'Temporal-driven async worker pool for ultra-large enterprise monorepos.', status: 'upcoming' },
  { id: 16, title: 'Phase 16 — Enterprise Security & Multi-Tenancy', desc: 'RBAC, audit logs, OAuth2 SSO & tenant isolation policies.', status: 'upcoming' },
  { id: 17, title: 'Phase 17 — Benchmarking & Evaluation', desc: 'SWE-bench evaluation, precision/recall metrics & model alignment.', status: 'upcoming' },
  { id: 18, title: 'Phase 18 — Production Hardening', desc: 'High availability, SLA guarantees, multi-region deployment & auto-scaling.', status: 'upcoming' },
];

export default function DashboardClientView({
  projects: initialProjects,
  totalProjects: initialTotalProjects,
  scans: initialScans,
  totalScans: initialTotalScans,
  latestManifest: initialLatestManifest,
  error: initialError,
}: Props) {
  const [showRoadmapDetails, setShowRoadmapDetails] = useState(false);
  const [projects, setProjects] = useState(initialProjects || []);
  const [totalProjects, setTotalProjects] = useState(initialTotalProjects || 0);
  const [scans, setScans] = useState(initialScans || []);
  const [totalScans, setTotalScans] = useState(initialTotalScans || 0);
  const [latestManifest, setLatestManifest] = useState(initialLatestManifest);
  const [apiError, setApiError] = useState<string | null>(initialError || null);

  useEffect(() => {
    let isMounted = true;
    async function loadLiveData() {
      try {
        const [projRes, scanRes] = await Promise.all([
          projectsApi.list(50, 0),
          scansApi.list(10, 0),
        ]);
        if (!isMounted) return;
        setProjects(projRes.items || []);
        setTotalProjects(projRes.total || 0);
        setScans(scanRes.items || []);
        setTotalScans(scanRes.total || 0);
        setApiError(null);

        const completedScan = scanRes?.items?.find((s) => s?.status === 'completed');
        if (completedScan) {
          try {
            const manifest = await scansApi.getManifest(completedScan.id);
            if (isMounted) setLatestManifest(manifest);
          } catch {
            // Optional manifest fallback
          }
        }
      } catch (err) {
        if (isMounted && initialProjects.length === 0) {
          setApiError('Unable to connect to IBM BOB API');
        }
      }
    }

    loadLiveData();
    return () => {
      isMounted = false;
    };
  }, []);

  const totalReposSum = projects.reduce((acc, p) => acc + (p.repository_count || 0), 0);
  const totalLinesScanned = latestManifest?.total_lines || 100779;

  return (
    <div className="max-w-7xl mx-auto space-y-8 pb-12">
      {/* 🚀 Hero Banner */}
      <div className="glass-card p-6 md:p-8 border border-gray-800/80 bg-gradient-to-br from-slate-950 via-gray-900 to-slate-900 shadow-2xl relative overflow-hidden">
        {/* Glow Spheres */}
        <div className="absolute top-0 right-0 w-96 h-96 bg-brand-500/15 rounded-full blur-3xl pointer-events-none -mr-24 -mt-24" />
        <div className="absolute bottom-0 left-0 w-96 h-96 bg-purple-500/15 rounded-full blur-3xl pointer-events-none -ml-24 -mb-24" />

        <div className="relative z-10 space-y-6">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
            <div className="space-y-2">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="px-3 py-1 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-400 text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 shadow-sm">
                  <Sparkles className="w-3.5 h-3.5 animate-pulse" /> IBM BOB Engine Phase 1 Active
                </span>
                <span className="px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" /> System Operational
                </span>
              </div>

              <h1 className="text-3xl md:text-4xl font-extrabold text-white tracking-tight leading-tight">
                Software Logic Intelligence <span className="text-gradient">& QA Platform</span>
              </h1>
              <p className="text-sm md:text-base text-gray-300 max-w-2xl leading-relaxed">
                Automated codebase ingestion, language distribution analysis, structural risk detection, and AI-powered QA intelligence.
              </p>
            </div>

            <div className="flex items-center gap-3 flex-wrap flex-shrink-0">
              <CreateProjectModal />
              <Link
                href="/projects"
                className="px-4 py-2.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-white text-sm font-semibold transition-all border border-gray-700/80 flex items-center gap-2 shadow-lg hover:shadow-gray-800/40 active:scale-95"
              >
                <GitBranch className="w-4 h-4 text-purple-400" />
                View Repositories
              </Link>
            </div>
          </div>

          {/* KPI Summary Strip */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-4 border-t border-gray-800/60">
            <div className="flex items-center gap-3.5 p-3.5 rounded-2xl bg-gray-900/80 border border-gray-800/80 shadow-inner">
              <div className="w-10 h-10 rounded-xl bg-brand-600/20 ring-1 ring-brand-500/30 flex items-center justify-center text-brand-400 flex-shrink-0">
                <FolderGit2 className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium">Projects</div>
                <div className="text-lg font-bold text-white">{formatNumber(totalProjects)}</div>
              </div>
            </div>

            <div className="flex items-center gap-3.5 p-3.5 rounded-xl bg-gray-900/80 border border-gray-800/80 shadow-inner">
              <div className="w-10 h-10 rounded-xl bg-purple-600/20 ring-1 ring-purple-500/30 flex items-center justify-center text-purple-400 flex-shrink-0">
                <GitBranch className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium">Repositories</div>
                <div className="text-lg font-bold text-white">{formatNumber(totalReposSum)}</div>
              </div>
            </div>

            <div className="flex items-center gap-3.5 p-3.5 rounded-xl bg-gray-900/80 border border-gray-800/80 shadow-inner">
              <div className="w-10 h-10 rounded-xl bg-cyan-600/20 ring-1 ring-cyan-500/30 flex items-center justify-center text-cyan-400 flex-shrink-0">
                <Code2 className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium">Lines Analyzed</div>
                <div className="text-lg font-bold text-white">{formatNumber(totalLinesScanned)}+</div>
              </div>
            </div>

            <div className="flex items-center gap-3.5 p-3.5 rounded-xl bg-gray-900/80 border border-gray-800/80 shadow-inner">
              <div className="w-10 h-10 rounded-xl bg-emerald-600/20 ring-1 ring-emerald-500/30 flex items-center justify-center text-emerald-400 flex-shrink-0">
                <Zap className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium">Current Phase</div>
                <div className="text-xs font-bold text-emerald-400 truncate">Phase 1 — Ingestion</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* API Error Banner */}
      {apiError && (
        <div className="glass-card p-4 border-red-800/40 bg-red-950/20 text-xs text-red-300 flex items-center gap-2">
          <span>⚠</span>
          <span>
            Unable to connect to IBM BOB API. Ensure backend server is running at{' '}
            <code className="text-red-200 font-mono">http://localhost:8000</code>
          </span>
        </div>
      )}

      {/* 🗺 18-Phase Architecture Roadmap Section */}
      <div className="glass-card overflow-hidden border border-gray-800/80 shadow-2xl">
        <div className="px-6 py-5 border-b border-gray-800/60 flex items-center justify-between flex-wrap gap-3 bg-gradient-to-r from-gray-900 via-slate-900 to-gray-900">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-brand-500/10 border border-brand-500/30 flex items-center justify-center text-brand-400">
              <Layers className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                18-Phase Architectural Intelligence Roadmap
              </h2>
              <p className="text-xs text-gray-400">
                Phase 1 Live — AST Parsing, Graph-RAG & Security Engines Scheduled
              </p>
            </div>
          </div>

          <button
            onClick={() => setShowRoadmapDetails(!showRoadmapDetails)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-xs font-medium text-gray-300 transition-all border border-gray-700"
          >
            {showRoadmapDetails ? (
              <>
                Collapse View <ChevronUp className="w-4 h-4" />
              </>
            ) : (
              <>
                View Full 18 Phases <ChevronDown className="w-4 h-4" />
              </>
            )}
          </button>
        </div>

        {/* Phase Summary Highlights Bar */}
        <div className="p-6 space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 rounded-2xl bg-emerald-950/20 border border-emerald-800/40 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4" /> Completed
                </span>
                <span className="text-xs text-emerald-300 font-mono">Phase 0</span>
              </div>
              <h3 className="text-sm font-bold text-white">Engineering Foundation</h3>
              <p className="text-xs text-gray-400 leading-relaxed">
                FastAPI backend, Async Database, Pydantic schemas & Next.js frontend setup.
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-brand-950/30 border border-brand-500/50 shadow-lg shadow-brand-950/40 space-y-2 relative overflow-hidden">
              <div className="absolute top-0 right-0 w-20 h-20 bg-brand-500/20 rounded-full blur-xl pointer-events-none" />
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-brand-400 uppercase tracking-wider flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-brand-400 animate-ping" /> Live Active
                </span>
                <span className="text-xs text-brand-300 font-mono">Phase 1</span>
              </div>
              <h3 className="text-sm font-bold text-white">Repository Ingestion & Language Analytics</h3>
              <p className="text-xs text-gray-300 leading-relaxed">
                Structural walking, safe exclusions, line counting & precise language distribution.
              </p>
            </div>

            <div className="p-4 rounded-2xl bg-gray-900/60 border border-gray-800 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-purple-400 uppercase tracking-wider flex items-center gap-1.5">
                  <Lock className="w-3.5 h-3.5" /> Next Up
                </span>
                <span className="text-xs text-purple-300 font-mono">Phases 2 — 18</span>
              </div>
              <h3 className="text-sm font-bold text-white">AST, Graph-RAG & QA Intelligence</h3>
              <p className="text-xs text-gray-400 leading-relaxed">
                Tree-sitter AST parsing, Control Flow Graphs, Vector RAG & automated QA reasoning.
              </p>
            </div>
          </div>

          {/* Expanded 18 Phase Grid */}
          {showRoadmapDetails && (
            <div className="pt-4 border-t border-gray-800/60 space-y-4 animate-fadeIn">
              <h3 className="text-sm font-bold text-gray-300 flex items-center gap-2">
                <Layers className="w-4 h-4 text-brand-400" /> Full 18-Phase Architecture Pipeline Matrix
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {ROADMAP_PHASES.map((phase) => {
                  const isCompleted = phase.status === 'completed';
                  const isActive = phase.status === 'active';
                  return (
                    <div
                      key={phase.id}
                      className={cn(
                        'p-3.5 rounded-xl border text-xs transition-all flex flex-col justify-between space-y-2',
                        isCompleted && 'bg-emerald-950/20 border-emerald-800/40 text-emerald-300',
                        isActive && 'bg-brand-950/40 border-brand-500/50 text-brand-200 ring-1 ring-brand-500/30 shadow-md',
                        !isCompleted && !isActive && 'bg-gray-900/40 border-gray-800/80 text-gray-400 hover:border-gray-700'
                      )}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-[11px] font-bold">Phase {phase.id}</span>
                        {isCompleted && (
                          <span className="badge text-[10px] bg-emerald-500/20 text-emerald-400 ring-emerald-500/30">
                            Completed
                          </span>
                        )}
                        {isActive && (
                          <span className="badge text-[10px] bg-brand-500/20 text-brand-400 ring-brand-500/40 animate-pulse">
                            Active Stage
                          </span>
                        )}
                        {!isCompleted && !isActive && (
                          <span className="text-[10px] text-gray-500 flex items-center gap-1 font-mono">
                            <Lock className="w-2.5 h-2.5" /> Scheduled
                          </span>
                        )}
                      </div>
                      <div className="font-semibold text-white text-xs">{phase.title.replace(`Phase ${phase.id} — `, '')}</div>
                      <div className="text-[11px] text-gray-400 leading-snug">{phase.desc}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* 📊 Codebase Distribution Analytics & Recent Projects */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Projects Grid */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-card overflow-hidden border border-gray-800/80 shadow-xl">
            <div className="px-6 py-4 border-b border-gray-800/60 flex items-center justify-between bg-gradient-to-r from-gray-900 to-slate-900">
              <h2 className="section-title flex items-center gap-2">
                <FolderGit2 className="w-4.5 h-4.5 text-brand-400" /> Software Projects
                <span className="ml-1 text-xs font-semibold text-gray-400 bg-gray-800 px-2 py-0.5 rounded-full">
                  {totalProjects}
                </span>
              </h2>
              <Link href="/projects" className="text-xs text-brand-400 hover:text-brand-300 font-semibold flex items-center gap-1">
                View All Projects <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {projects.length === 0 ? (
              <div className="px-6 py-12 text-center space-y-3">
                <FolderGit2 className="w-10 h-10 text-gray-700 mx-auto" />
                <p className="text-sm text-gray-500">No projects created yet.</p>
                <CreateProjectModal />
              </div>
            ) : (
              <div className="divide-y divide-gray-800/40">
                {projects.slice(0, 5).map((project) => (
                  <Link
                    key={project.id}
                    href={`/projects/${project.id}`}
                    className="flex items-center justify-between px-6 py-4.5 hover:bg-gray-800/50 transition-colors group"
                  >
                    <div className="flex items-center gap-4 min-w-0">
                      <div className="w-10 h-10 rounded-xl bg-brand-600/20 ring-1 ring-brand-500/30 flex items-center justify-center flex-shrink-0 text-brand-400 group-hover:bg-brand-600 group-hover:text-white transition-all">
                        <FolderGit2 className="w-5 h-5" />
                      </div>
                      <div className="min-w-0 space-y-0.5">
                        <div className="text-sm font-bold text-white group-hover:text-brand-300 transition-colors flex items-center gap-1.5 truncate">
                          {project.name}
                          <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-all text-brand-400 -translate-x-1 group-hover:translate-x-0" />
                        </div>
                        {project.description && (
                          <p className="text-xs text-gray-400 truncate max-w-md">
                            {project.description}
                          </p>
                        )}
                        <div className="text-[11px] text-gray-500 font-mono">
                          {project.id.substring(0, 8)}…
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-4 text-right flex-shrink-0">
                      <div className="flex items-center gap-1.5 text-purple-400 bg-purple-950/40 ring-1 ring-purple-800/40 px-2.5 py-1 rounded-full text-xs font-semibold">
                        <GitBranch className="w-3.5 h-3.5" />
                        <span>{project.repository_count} repos</span>
                      </div>
                      <div className="text-xs text-gray-500 hidden sm:block font-sans">
                        {formatDate(project.created_at)}
                      </div>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Col: Latest Scan Analysis Summary & Scans List */}
        <div className="space-y-6">
          {/* Latest Manifest Summary Card */}
          {latestManifest && (
            <div className="glass-card overflow-hidden border border-gray-800/80 shadow-xl space-y-4">
              <div className="px-5 py-4 border-b border-gray-800/60 bg-gradient-to-r from-gray-900 to-slate-900 flex items-center justify-between">
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-brand-400" /> Latest Scan Code Metrics
                </h3>
                <Link
                  href={`/scans/${latestManifest.scan_id}`}
                  className="text-xs text-brand-400 hover:text-brand-300 font-medium"
                >
                  Report →
                </Link>
              </div>

              <div className="p-5 space-y-4">
                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3 rounded-xl bg-gray-900/80 border border-gray-800">
                    <div className="text-[11px] text-gray-400">Total Lines</div>
                    <div className="text-base font-bold text-white">{formatNumber(latestManifest.total_lines)}</div>
                  </div>
                  <div className="p-3 rounded-xl bg-gray-900/80 border border-gray-800">
                    <div className="text-[11px] text-gray-400">Total Size</div>
                    <div className="text-base font-bold text-white">{formatBytes(latestManifest.total_bytes)}</div>
                  </div>
                </div>

                {/* Languages Breakdown */}
                {latestManifest.languages?.length > 0 && (
                  <div className="space-y-2.5 pt-2 border-t border-gray-800/60">
                    <div className="text-xs font-semibold text-gray-400 flex justify-between">
                      <span>Languages Breakdown</span>
                      <span>{latestManifest.languages.length} detected</span>
                    </div>

                    {/* Horizontal Bar */}
                    <div className="h-2 w-full bg-gray-800 rounded-full overflow-hidden flex gap-0.5">
                      {latestManifest.languages.map((lang: any) => (
                        <div
                          key={lang.language}
                          className="h-full first:rounded-l-full last:rounded-r-full"
                          style={{
                            width: `${Math.max(lang.percentage, 1)}%`,
                            backgroundColor: languageColor(lang.language),
                          }}
                          title={`${lang.language}: ${lang.percentage.toFixed(1)}%`}
                        />
                      ))}
                    </div>

                    <div className="space-y-1.5 pt-1">
                      {latestManifest.languages.slice(0, 4).map((lang: any) => (
                        <div key={lang.language} className="flex items-center justify-between text-xs">
                          <div className="flex items-center gap-2">
                            <span
                              className="w-2.5 h-2.5 rounded-full"
                              style={{ backgroundColor: languageColor(lang.language) }}
                            />
                            <span className="text-gray-300 font-medium">{lang.language}</span>
                          </div>
                          <span className="text-gray-400 font-mono">{lang.percentage.toFixed(1)}%</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Scans Timeline Feed */}
          <div className="glass-card overflow-hidden border border-gray-800/80 shadow-xl">
            <div className="px-5 py-4 border-b border-gray-800/60 bg-gradient-to-r from-gray-900 to-slate-900 flex items-center justify-between">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Activity className="w-4 h-4 text-emerald-400" /> Recent Scans Activity
              </h3>
              <span className="text-xs text-gray-500 font-mono">{totalScans} Total</span>
            </div>

            {scans.length === 0 ? (
              <div className="p-6 text-center text-xs text-gray-500 space-y-1">
                <p>No scans recorded yet.</p>
                <p>Go to any repository to run your first code scan!</p>
              </div>
            ) : (
              <div className="divide-y divide-gray-800/50">
                {scans.slice(0, 4).map((scan) => (
                  <Link
                    key={scan.id}
                    href={`/scans/${scan.id}`}
                    className="flex items-center justify-between p-4 hover:bg-gray-800/40 transition-colors group text-xs"
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-7 h-7 rounded-lg bg-gray-800 flex items-center justify-center">
                        <Play className="w-3.5 h-3.5 text-green-400" />
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-bold text-white group-hover:text-brand-300">
                            {scan.id.substring(0, 8)}…
                          </span>
                          <span className={cn('badge text-[10px]', statusColor(scan.status))}>
                            {scan.status.toUpperCase()}
                          </span>
                        </div>
                        <div className="text-[11px] text-gray-500 mt-0.5">
                          {formatDate(scan.created_at)}
                        </div>
                      </div>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
