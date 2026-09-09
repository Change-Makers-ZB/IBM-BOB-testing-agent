'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import {
  CheckCircle2,
  Clock,
  Download,
  FileText,
  Sparkles,
  RefreshCw,
  Eye,
} from 'lucide-react';
import { phaseReportsApi, PhaseSummaryItem, reportsApi } from '@/lib/api';
import ReportViewerModal from '@/components/reports/ReportViewerModal';

interface Props {
  projectId: string;
}

export default function PhasesDashboardPanel({ projectId }: Props) {
  const [phases, setPhases] = useState<PhaseSummaryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeFormatMenu, setActiveFormatMenu] = useState<string | null>(null);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [modalTitle, setModalTitle] = useState('');
  const [modalContent, setModalContent] = useState('');
  const [modalDownloadUrl, setModalDownloadUrl] = useState<string | undefined>();
  const [modalFilenameStem, setModalFilenameStem] = useState('report');

  useEffect(() => {
    async function fetchPhases() {
      try {
        setLoading(true);
        const data = await phaseReportsApi.listPhases(projectId);
        setPhases(data.phases);
      } catch (err: any) {
        console.error('Failed to load phase registry:', err);
        setError(err.message || 'Failed to load phase registry');
      } finally {
        setLoading(false);
      }
    }
    fetchPhases();
  }, [projectId]);

  const handleDownload = (phaseId: string, format: string) => {
    const url = phaseReportsApi.getDownloadUrl(projectId, phaseId, format);
    reportsApi.downloadFile(url, `ibm-bob-phase-${phaseId.toLowerCase()}-report.${format}`);
    setActiveFormatMenu(null);
  };

  const handleOpenInBrowser = (phaseId: string) => {
    const url = phaseReportsApi.getDownloadUrl(projectId, phaseId, 'html');
    reportsApi.openReportInNewTab(url);
    setActiveFormatMenu(null);
  };

  const handlePreviewPhase = async (p: PhaseSummaryItem) => {
    try {
      const text = await reportsApi.getPhaseReportText(p.phase_number);
      setModalTitle(`Phase ${p.phase_number}: ${p.name}`);
      setModalContent(text);
      setModalDownloadUrl(phaseReportsApi.getDownloadUrl(projectId, p.phase_id, 'pdf'));
      setModalFilenameStem(`ibm-bob-phase-${p.phase_id.toLowerCase()}-report`);
      setIsModalOpen(true);
    } catch (err) {
      console.error('Failed to load phase preview:', err);
    }
  };

  const completedCount = phases.filter((p) => p.status === 'COMPLETED').length;
  const avgCompletion =
    phases.length > 0
      ? Math.round(phases.reduce((acc, curr) => acc + curr.completion_score, 0) / phases.length)
      : 100;

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="flex items-center gap-3 text-cyan-400">
          <RefreshCw className="w-6 h-6 animate-spin" />
          <span className="text-sm font-semibold">Loading Phase Registry & Intelligence Data...</span>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className="space-y-8">
        {/* Error Alert */}
        {error && (
          <div className="glass-card p-4 border-red-800/40 bg-red-950/20 text-xs text-red-300 flex items-center gap-2">
            <span>⚠</span>
            <span>{error}</span>
          </div>
        )}

        {/* Header Banner */}
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-gray-950 via-slate-900 to-indigo-950 border border-gray-800 p-8 shadow-2xl">
          <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-6">
            <div>
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 text-xs font-semibold uppercase tracking-wider mb-3">
                <Sparkles className="w-3.5 h-3.5" />
                IBM BOB Universal Phase Engine
              </div>
              <h1 className="text-3xl font-extrabold text-white tracking-tight">
                Software Intelligence & Quality Phases
              </h1>
              <p className="mt-2 text-sm text-gray-400 max-w-2xl">
                Deterministic, evidence-backed implementation reports across all 18 platform engineering phases.
              </p>
            </div>

            <div className="flex items-center gap-4 bg-white/5 border border-white/10 rounded-2xl p-4 backdrop-blur-md">
              <div className="text-center px-4 border-r border-gray-800">
                <div className="text-2xl font-black text-emerald-400">{completedCount} / 18</div>
                <div className="text-[10px] uppercase tracking-wider font-semibold text-gray-400 mt-0.5">Phases Completed</div>
              </div>
              <div className="text-center px-4">
                <div className="text-2xl font-black text-cyan-400">{avgCompletion}%</div>
                <div className="text-[10px] uppercase tracking-wider font-semibold text-gray-400 mt-0.5">Avg Platform Score</div>
              </div>
            </div>
          </div>
        </div>

        {/* Grid of 18 Phase Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {phases.map((p) => {
            const isCompleted = p.status === 'COMPLETED';

            return (
              <div
                key={p.phase_id}
                className="group relative rounded-2xl bg-gray-900/90 border border-gray-800 hover:border-cyan-500/50 p-6 transition-all duration-300 shadow-lg hover:shadow-cyan-950/20 flex flex-col justify-between"
              >
                <div>
                  {/* Header Badge */}
                  <div className="flex items-center justify-between mb-4">
                    <span className="text-xs font-mono font-bold text-cyan-400 bg-cyan-950/70 border border-cyan-800/60 px-2.5 py-1 rounded-lg">
                      PHASE {p.phase_number < 10 ? `0${p.phase_number}` : p.phase_number}
                    </span>
                    <span
                      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold ${
                        isCompleted
                          ? 'bg-emerald-950/80 text-emerald-400 border border-emerald-800/60'
                          : 'bg-amber-950/80 text-amber-400 border border-amber-800/60'
                      }`}
                    >
                      {isCompleted ? <CheckCircle2 className="w-3.5 h-3.5" /> : <Clock className="w-3.5 h-3.5" />}
                      {p.status}
                    </span>
                  </div>

                  {/* Title */}
                  <h3 className="text-lg font-bold text-white group-hover:text-cyan-300 transition-colors line-clamp-1">
                    {p.name}
                  </h3>
                  <p className="text-xs text-gray-400 mt-1 line-clamp-2">{p.category} Category • {p.capabilities_count} Capabilities</p>

                  {/* Completion Bar */}
                  <div className="mt-5 space-y-1.5">
                    <div className="flex justify-between text-xs font-semibold">
                      <span className="text-gray-400">Implementation Completion</span>
                      <span className="text-cyan-400">{p.completion_score}%</span>
                    </div>
                    <div className="h-2 w-full bg-gray-800 rounded-full overflow-hidden">
                      <div
                        className={`h-full transition-all duration-500 rounded-full ${
                          isCompleted
                            ? 'bg-gradient-to-r from-emerald-500 to-teal-400'
                            : 'bg-gradient-to-r from-cyan-500 to-blue-500'
                        }`}
                        style={{ width: `${p.completion_score}%` }}
                      />
                    </div>
                  </div>
                </div>

                {/* Card Footer Actions */}
                <div className="mt-6 pt-4 border-t border-gray-800/80 flex items-center justify-between gap-2">
                  <Link
                    href={`/projects/${projectId}/phases/${p.phase_id}`}
                    className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold
                               bg-gray-800 hover:bg-gray-700 text-white transition-colors border border-gray-700"
                  >
                    <FileText className="w-3.5 h-3.5 text-cyan-400" />
                    View Details
                  </Link>

                  <button
                    onClick={() => handlePreviewPhase(p)}
                    className="inline-flex items-center justify-center p-2 rounded-xl text-purple-300 bg-purple-950/60 hover:bg-purple-900 border border-purple-800/50 transition-colors cursor-pointer"
                    title="Preview In-App Report"
                  >
                    <Eye className="w-4 h-4" />
                  </button>

                  {/* Download Menu Button */}
                  <div className="relative">
                    <button
                      onClick={() => setActiveFormatMenu(activeFormatMenu === p.phase_id ? null : p.phase_id)}
                      className="inline-flex items-center justify-center p-2 rounded-xl text-gray-300 bg-gray-800 hover:bg-cyan-950 hover:text-cyan-400 border border-gray-700 transition-colors cursor-pointer"
                      title="Download Report Formats"
                    >
                      <Download className="w-4 h-4" />
                    </button>

                    {activeFormatMenu === p.phase_id && (
                      <div className="absolute right-0 bottom-12 w-52 rounded-xl bg-gray-900 border border-gray-700 shadow-2xl z-50 p-1.5 space-y-1">
                        <button
                          onClick={() => handleOpenInBrowser(p.phase_id)}
                          className="w-full flex items-center gap-2 px-2.5 py-1.5 text-xs text-emerald-300 hover:text-white hover:bg-emerald-900/50 rounded-lg cursor-pointer text-left font-semibold"
                        >
                          🔗 Open in Browser (View)
                        </button>
                        <div className="border-t border-gray-800 my-1" />
                        <button
                          onClick={() => handleDownload(p.phase_id, 'html')}
                          className="w-full flex items-center gap-2 px-2.5 py-1.5 text-xs text-gray-300 hover:text-white hover:bg-white/10 rounded-lg cursor-pointer text-left"
                        >
                          🌐 Download HTML
                        </button>
                        <button
                          onClick={() => handleDownload(p.phase_id, 'pdf')}
                          className="w-full flex items-center gap-2 px-2.5 py-1.5 text-xs text-gray-300 hover:text-white hover:bg-white/10 rounded-lg cursor-pointer text-left"
                        >
                          📄 Download PDF
                        </button>
                        <button
                          onClick={() => handleDownload(p.phase_id, 'json')}
                          className="w-full flex items-center gap-2 px-2.5 py-1.5 text-xs text-gray-300 hover:text-white hover:bg-white/10 rounded-lg cursor-pointer text-left"
                        >
                          &#123;&#125; Download JSON
                        </button>
                        <button
                          onClick={() => handleDownload(p.phase_id, 'csv')}
                          className="w-full flex items-center gap-2 px-2.5 py-1.5 text-xs text-gray-300 hover:text-white hover:bg-white/10 rounded-lg cursor-pointer text-left"
                        >
                          📊 Download CSV
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* In-App Report Viewer Modal */}
      <ReportViewerModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={modalTitle}
        reportContent={modalContent}
        downloadUrl={modalDownloadUrl}
        filenameStem={modalFilenameStem}
      />
    </>
  );
}
