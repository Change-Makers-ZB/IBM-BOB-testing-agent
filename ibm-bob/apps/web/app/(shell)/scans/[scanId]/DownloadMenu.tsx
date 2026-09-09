'use client';

import { useState, useRef, useEffect } from 'react';
import { Download, FileText, ChevronDown, Sparkles, Eye, ExternalLink } from 'lucide-react';
import { reportsApi } from '@/lib/api';
import ReportViewerModal from '@/components/reports/ReportViewerModal';
import DownloadReportButton, {
  ScanReportData,
  ManifestReportData,
  ASTSummaryData,
  ResolutionSummaryData,
  CallGraphSummaryData,
  CFGSummaryData,
  DataFlowSummaryData,
  SymbolReportItem,
  DependencyReportItem,
} from './DownloadReportButton';

interface Props {
  scanId: string;
  scan: ScanReportData;
  manifest: ManifestReportData | null;
  astSummary?: ASTSummaryData | null;
  resolutionSummary?: ResolutionSummaryData | null;
  callGraphSummary?: CallGraphSummaryData | null;
  cfgSummary?: CFGSummaryData | null;
  dataFlowSummary?: DataFlowSummaryData | null;
  uckgSummary?: any | null;
  logicSummary?: any | null;
  symbols?: SymbolReportItem[];
  dependencies?: DependencyReportItem[];
}

export default function DownloadMenu({
  scanId,
  scan,
  manifest,
  astSummary,
  resolutionSummary,
  callGraphSummary,
  cfgSummary,
  dataFlowSummary,
  uckgSummary,
  logicSummary,
  symbols,
  dependencies,
}: Props) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [modalTitle, setModalTitle] = useState('');
  const [modalContent, setModalContent] = useState('');
  const [modalDownloadUrl, setModalDownloadUrl] = useState<string | undefined>();
  const [modalFilenameStem, setModalFilenameStem] = useState('report');
  const [loadingPreview, setLoadingPreview] = useState(false);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleDownloadMaster = (format: 'md' | 'html' = 'html') => {
    const url = reportsApi.getScanMarkdownReportUrl(scanId, format);
    reportsApi.downloadFile(url, `ibm-bob-scan-${scanId.substring(0, 8)}-report.${format}`);
    setIsOpen(false);
  };

  const handleOpenMasterInBrowser = () => {
    const url = reportsApi.getScanMarkdownReportUrl(scanId, 'html');
    reportsApi.openReportInNewTab(url);
    setIsOpen(false);
  };

  const handlePreviewMaster = async () => {
    setLoadingPreview(true);
    try {
      const text = await reportsApi.getScanReportText(scanId);
      setModalTitle(`Master Scan Analysis Report (${scanId.substring(0, 8)})`);
      setModalContent(text);
      setModalDownloadUrl(reportsApi.getScanMarkdownReportUrl(scanId));
      setModalFilenameStem(`ibm-bob-scan-${scanId.substring(0, 8)}-report`);
      setIsModalOpen(true);
    } catch (err) {
      console.error('Failed to load master report preview:', err);
    } finally {
      setLoadingPreview(false);
      setIsOpen(false);
    }
  };

  const handleDownloadPhase = (url: string, filename: string) => {
    reportsApi.downloadFile(url, filename);
    setIsOpen(false);
  };

  const handleOpenPhaseInBrowser = (url: string) => {
    reportsApi.openReportInNewTab(url);
    setIsOpen(false);
  };

  const handlePreviewPhase = async (phaseNum: number, name: string, url: string, filenameStem: string) => {
    setLoadingPreview(true);
    try {
      const text = await reportsApi.getPhaseReportText(phaseNum);
      setModalTitle(name);
      setModalContent(text);
      setModalDownloadUrl(url);
      setModalFilenameStem(filenameStem);
      setIsModalOpen(true);
    } catch (err) {
      console.error(`Failed to load preview for phase ${phaseNum}:`, err);
    } finally {
      setLoadingPreview(false);
      setIsOpen(false);
    }
  };

  const phases = [
    { num: 1, name: 'Phase 1: Ingestion & Manifest Report', url: reportsApi.getPhase1ReportUrl(), filenameStem: 'phase-1-report', icon: '📁' },
    { num: 2, name: 'Phase 2: AST Code Intelligence Report', url: reportsApi.getPhase2ReportUrl(), filenameStem: 'phase-2-report', icon: '🌲' },
    { num: 3, name: 'Phase 3: Symbol & Scope Intelligence', url: reportsApi.getPhase3ReportUrl(), filenameStem: 'phase-3-report', icon: '🔗' },
    { num: 4, name: 'Phase 4: Call Graph Intelligence', url: reportsApi.getPhase4ReportUrl(), filenameStem: 'phase-4-report', icon: '⚡' },
    { num: 5, name: 'Phase 5: Control Flow Intelligence', url: reportsApi.getPhase5ReportUrl(), filenameStem: 'phase-5-report', icon: '🌿' },
    { num: 6, name: 'Phase 6: Data Flow Intelligence', url: reportsApi.getPhase6ReportUrl(), filenameStem: 'phase-6-report', icon: '🔀' },
    { num: 7, name: 'Phase 7: Knowledge Graph (UCKG) Report', url: reportsApi.getPhase7ReportUrl(), filenameStem: 'phase-7-report', icon: '🧠' },
    { num: 8, name: 'Phase 8: Logic Intelligence (LIE) Report', url: reportsApi.getPhase8ReportUrl(), filenameStem: 'phase-8-report', icon: '⚡' },
    { num: 9, name: 'Phase 9: AI Code Reasoning (ACRE) Report', url: reportsApi.getPhase9ReportUrl(), filenameStem: 'phase-9-report', icon: '🤖' },
    { num: 10, name: 'Phase 10: QA Intelligence (QAI) Report', url: reportsApi.getPhase10ReportUrl(), filenameStem: 'phase-10-report', icon: '🧪' },
    { num: 11, name: 'Phase 11: Intelligent Test Engine (ITE) Report', url: reportsApi.getPhase11ReportUrl(), filenameStem: 'phase-11-report', icon: '⚙️' },
    { num: 12, name: 'Phase 12: Secure Test Execution (STERE) Report', url: reportsApi.getPhaseReportUrl(12), filenameStem: 'phase-12-report', icon: '🔒' },
    { num: 13, name: 'Phase 13: Defect Intelligence (DIE) Report', url: reportsApi.getPhaseReportUrl(13), filenameStem: 'phase-13-report', icon: '🐛' },
    { num: 14, name: 'Phase 14: Code Repair (ICRE) Report', url: reportsApi.getPhaseReportUrl(14), filenameStem: 'phase-14-report', icon: '🛠️' },
    { num: 15, name: 'Phase 15: Continuous Quality (CQI) Report', url: reportsApi.getPhaseReportUrl(15), filenameStem: 'phase-15-report', icon: '🔄' },
    { num: 16, name: 'Phase 16: Release Intelligence Report', url: reportsApi.getPhaseReportUrl(16), filenameStem: 'phase-16-report', icon: '🚀' },
    { num: 17, name: 'Phase 17: Production Runtime Report', url: reportsApi.getPhaseReportUrl(17), filenameStem: 'phase-17-report', icon: '⚡' },
    { num: 18, name: 'Phase 18: Predictive Quality Report', url: reportsApi.getPhaseReportUrl(18), filenameStem: 'phase-18-report', icon: '🔮' },
  ];

  return (
    <>
      <div className="relative inline-block text-left" ref={dropdownRef}>
        <div className="flex items-center gap-2">
          {manifest && (
            <DownloadReportButton
              scan={scan}
              manifest={manifest}
              astSummary={astSummary}
              resolutionSummary={resolutionSummary}
              callGraphSummary={callGraphSummary}
              cfgSummary={cfgSummary}
              dataFlowSummary={dataFlowSummary}
              uckgSummary={uckgSummary}
              logicSummary={logicSummary}
              symbols={symbols}
              dependencies={dependencies}
            />
          )}

          <button
            onClick={() => setIsOpen(!isOpen)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold
                       bg-gradient-to-r from-cyan-500 to-blue-600 text-white
                       hover:from-cyan-400 hover:to-blue-500
                       transition-all duration-200 shadow-lg shadow-cyan-900/30
                       active:scale-95 focus:outline-none cursor-pointer"
            title="View & Download Phase & Master Reports"
          >
            <FileText className="w-4 h-4" />
            Download / View Reports
            <ChevronDown className={`w-4 h-4 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
          </button>
        </div>

<<<<<<< HEAD
        {isOpen && (
          <div className="absolute right-0 mt-2 w-96 rounded-2xl bg-slate-900 border border-slate-700 shadow-2xl z-[60] overflow-hidden ring-1 ring-white/10 backdrop-blur-xl">
            <div className="px-4 py-3 border-b border-slate-800 bg-white/5 flex items-center justify-between">
              <span className="text-xs font-bold text-slate-200 uppercase tracking-wider flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
                Reports & Executive Previews
              </span>
              <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950/60 px-2 py-0.5 rounded-full border border-cyan-800/50">
                18 Phases
              </span>
            </div>

            <div className="p-2 space-y-1 max-h-[65vh] overflow-y-auto">
              {/* Master Report Section */}
              <div className="p-2 rounded-xl bg-purple-950/30 border border-purple-800/40 space-y-2">
                <div className="flex items-center justify-between">
                  <div className="font-bold text-xs text-white">Master Scan Report</div>
                  <button
                    onClick={handlePreviewMaster}
                    disabled={loadingPreview}
                    className="inline-flex items-center gap-1 px-2 py-1 rounded-lg bg-purple-600 hover:bg-purple-500 text-white text-[11px] font-semibold transition-colors cursor-pointer"
                  >
                    <Eye className="w-3 h-3" />
                    Preview
                  </button>
                </div>
                <div className="text-[10px] text-gray-400">Scan ID: `{scanId.substring(0, 8)}`</div>
                <div className="flex items-center gap-2 pt-1">
                  <button
                    onClick={handleOpenMasterInBrowser}
                    className="flex-1 px-2.5 py-1 rounded-lg bg-emerald-900/60 hover:bg-emerald-800 text-emerald-200 text-[11px] font-medium text-center transition-colors inline-flex items-center justify-center gap-1"
                    title="Open in a new browser tab"
                  >
                    <ExternalLink className="w-3 h-3" /> View
                  </button>
                  <button
                    onClick={() => handleDownloadMaster('html')}
                    className="flex-1 px-2.5 py-1 rounded-lg bg-cyan-900/60 hover:bg-cyan-800 text-cyan-200 text-[11px] font-medium text-center transition-colors"
                  >
                    .HTML
                  </button>
                  <button
                    onClick={() => handleDownloadMaster('md')}
                    className="flex-1 px-2.5 py-1 rounded-lg bg-purple-900/60 hover:bg-purple-800 text-purple-200 text-[11px] font-medium text-center transition-colors"
                  >
                    .MD
                  </button>
                </div>
              </div>

              <div className="my-1.5 border-t border-gray-800/80" />

              {/* Individual Phase Reports */}
              <div className="text-[10px] font-semibold text-gray-500 uppercase tracking-wider px-3 py-1">
                Phase Reports & Downloads
              </div>

              {phases.map((p) => (
                <div
                  key={p.num}
                  className="flex items-center justify-between px-3 py-1.5 rounded-xl hover:bg-white/5 transition-colors group"
                >
                  <div className="flex items-center gap-2 min-w-0 flex-1">
                    <span className="text-sm">{p.icon}</span>
                    <span className="truncate text-xs font-medium text-gray-300 group-hover:text-white">
                      {p.name}
                    </span>
                  </div>

                  <div className="flex items-center gap-1 flex-shrink-0">
                    <button
                      onClick={() => handlePreviewPhase(p.num, p.name, p.url, p.filenameStem)}
                      className="p-1 rounded-lg text-gray-400 hover:text-cyan-400 hover:bg-cyan-950/60 transition-colors"
                      title="Preview in-app modal"
                    >
                      <Eye className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleOpenPhaseInBrowser(p.url)}
                      className="p-1 rounded-lg text-gray-400 hover:text-emerald-400 hover:bg-emerald-950/60 transition-colors"
                      title="Open report in new browser tab"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleDownloadPhase(p.url, `${p.filenameStem}.html`)}
                      className="p-1 rounded-lg text-gray-400 hover:text-purple-400 hover:bg-purple-950/60 transition-colors"
                      title="Download HTML report"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
=======
      {isOpen && (
        <div className="absolute right-0 mt-2 w-84 sm:w-92 rounded-2xl bg-gray-900/95 border border-gray-800 shadow-2xl z-50 overflow-hidden ring-1 ring-white/10 backdrop-blur-2xl">
          <div className="px-4 py-3 border-b border-gray-800 bg-white/5 flex items-center justify-between">
            <span className="text-xs font-bold text-gray-300 uppercase tracking-wider flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
              Downloadable Reports
            </span>
            <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950/60 px-2 py-0.5 rounded-full border border-cyan-800/50">
              18 Phases
            </span>
          </div>

          <div
            className="p-2 space-y-1 max-h-[380px] sm:max-h-[420px] overflow-y-auto overscroll-contain"
            style={{
              scrollbarWidth: 'thin',
              scrollbarColor: 'rgb(55 65 81) transparent',
            }}
          >
            {/* Master Markdown Report */}
            <button
              onClick={handleDownloadMasterMd}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left text-xs font-semibold
                         text-purple-300 bg-purple-950/30 hover:bg-purple-900/50 border border-purple-800/40
                         transition-colors cursor-pointer group"
            >
              <div className="w-7 h-7 rounded-lg bg-purple-500/20 flex items-center justify-center text-purple-400 flex-shrink-0 group-hover:scale-110 transition-transform">
                <Download className="w-3.5 h-3.5" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="font-bold text-white group-hover:text-purple-200">Master Scan Report (.md)</div>
                <div className="text-[10px] text-gray-400 truncate">All phases combined for Scan `{scanId.substring(0, 8)}`</div>
              </div>
            </button>

            <div className="my-1.5 border-t border-gray-800/80" />

            {/* Individual Phase Reports */}
            <div className="text-[10px] font-semibold text-gray-500 uppercase tracking-wider px-3 py-1">
              Phase Architectural Reports (.md)
            </div>

            {phases.map((p) => (
              <button
                key={p.name}
                onClick={() => handleDownloadPhase(p.url, p.filename)}
                className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-left text-xs font-medium
                           text-gray-300 hover:text-white hover:bg-white/5 transition-colors cursor-pointer group"
              >
                <span className="text-sm">{p.icon}</span>
                <span className="truncate flex-1">{p.name}</span>
                <Download className="w-3.5 h-3.5 text-gray-500 group-hover:text-cyan-400 flex-shrink-0 transition-colors" />
              </button>
            ))}
>>>>>>> 2bb55325bd0c496214e44332dd9328bfc004b939
          </div>
        )}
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
