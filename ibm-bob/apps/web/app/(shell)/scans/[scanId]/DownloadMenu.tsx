'use client';

import { useState, useRef, useEffect } from 'react';
import { Download, FileText, ChevronDown, Check, Sparkles } from 'lucide-react';
import { reportsApi } from '@/lib/api';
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
  symbols,
  dependencies,
}: Props) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleDownloadMasterMd = () => {
    reportsApi.downloadFile(
      reportsApi.getScanMarkdownReportUrl(scanId),
      `ibm-bob-scan-${scanId.substring(0, 8)}-report.md`
    );
    setIsOpen(false);
  };

  const handleDownloadPhase = (url: string, filename: string) => {
    reportsApi.downloadFile(url, filename);
    setIsOpen(false);
  };

  const phases = [
    { name: 'Phase 1: Ingestion & Manifest Report', url: reportsApi.getPhase1ReportUrl(), filename: 'phase-1-report.md', icon: '📁' },
    { name: 'Phase 2: AST Code Intelligence Report', url: reportsApi.getPhase2ReportUrl(), filename: 'phase-2-report.md', icon: '🌲' },
    { name: 'Phase 3: Symbol & Scope Intelligence', url: reportsApi.getPhase3ReportUrl(), filename: 'phase-3-report.md', icon: '🔗' },
    { name: 'Phase 4: Call Graph Intelligence', url: reportsApi.getPhase4ReportUrl(), filename: 'phase-4-report.md', icon: '⚡' },
    { name: 'Phase 5: Control Flow Intelligence', url: reportsApi.getPhase5ReportUrl(), filename: 'phase-5-report.md', icon: '🌿' },
    { name: 'Phase 6: Data Flow Intelligence', url: reportsApi.getPhase6ReportUrl(), filename: 'phase-6-report.md', icon: '🔀' },
    { name: 'Phase 7: Knowledge Graph (UCKG) Report', url: reportsApi.getPhase7ReportUrl(), filename: 'phase-7-report.md', icon: '🧠' },
    { name: 'Phase 8: Logic Intelligence (LIE) Report', url: reportsApi.getPhase8ReportUrl(), filename: 'phase-8-report.md', icon: '⚡' },
    { name: 'Phase 9: AI Code Reasoning (ACRE) Report', url: reportsApi.getPhase9ReportUrl(), filename: 'phase-9-report.md', icon: '🤖' },
    { name: 'Phase 10: QA Intelligence (QAI) Report', url: reportsApi.getPhase10ReportUrl(), filename: 'phase-10-report.md', icon: '🧪' },
    { name: 'Phase 11: Intelligent Test Engine (ITE) Report', url: reportsApi.getPhase11ReportUrl(), filename: 'phase-11-report.md', icon: '⚙️' },
    { name: 'Phase 12: Secure Test Execution (STERE) Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase12/download`, filename: 'phase-12-report.md', icon: '🔒' },
    { name: 'Phase 13: Defect Intelligence (DIE) Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase13/download`, filename: 'phase-13-report.md', icon: '🐛' },
    { name: 'Phase 14: Code Repair (ICRE) Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase14/download`, filename: 'phase-14-report.md', icon: '🛠️' },
    { name: 'Phase 15: Continuous Quality (CQI) Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase15/download`, filename: 'phase-15-report.md', icon: '🔄' },
    { name: 'Phase 16: Release Intelligence Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase16/download`, filename: 'phase-16-report.md', icon: '🚀' },
    { name: 'Phase 17: Production Runtime Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase17/download`, filename: 'phase-17-report.md', icon: '⚡' },
    { name: 'Phase 18: Predictive Quality Report', url: `${process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'}/api/v1/reports/phase18/download`, filename: 'phase-18-report.md', icon: '🔮' },
  ];


  return (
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
          title="Download Phase & Master Markdown Reports"
        >
          <FileText className="w-4 h-4" />
          Download Reports
          <ChevronDown className={`w-4 h-4 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
        </button>
      </div>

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
          </div>
        </div>
      )}
    </div>
  );
}
