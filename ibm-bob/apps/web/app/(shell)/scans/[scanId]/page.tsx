import type { Metadata } from 'next';
import Link from 'next/link';
import {
  Activity,
  FileCode,
  BarChart3,
  HardDrive,
  AlignLeft,
  AlertCircle,
  Clock,
  CheckCircle2,
  Layers,
  Binary,
  FileX,
  ArrowLeft,
  Cpu,
} from 'lucide-react';
import { scansApi } from '@/lib/api';
import {
  cn,
  formatBytes,
  formatDate,
  formatDuration,
  formatNumber,
  languageColor,
  statusColor,
} from '@/lib/utils';
import ScanPoller from './ScanPoller';
import DownloadReportButton from './DownloadReportButton';

export const dynamic = 'force-dynamic';

interface Props {
  params: { scanId: string };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return { title: `Scan Report ${params.scanId.substring(0, 8)} — IBM BOB` };
}

function StatCard({
  label,
  value,
  icon: Icon,
  accent = 'indigo',
}: {
  label: string;
  value: string | number;
  icon?: React.ElementType;
  accent?: string;
}) {
  const accentMap: Record<string, string> = {
    indigo: 'from-indigo-500/10 to-indigo-500/5 ring-indigo-500/20 text-indigo-400',
    purple: 'from-purple-500/10 to-purple-500/5 ring-purple-500/20 text-purple-400',
    emerald: 'from-emerald-500/10 to-emerald-500/5 ring-emerald-500/20 text-emerald-400',
    amber: 'from-amber-500/10 to-amber-500/5 ring-amber-500/20 text-amber-400',
    rose: 'from-rose-500/10 to-rose-500/5 ring-rose-500/20 text-rose-400',
    sky: 'from-sky-500/10 to-sky-500/5 ring-sky-500/20 text-sky-400',
    teal: 'from-teal-500/10 to-teal-500/5 ring-teal-500/20 text-teal-400',
    fuchsia: 'from-fuchsia-500/10 to-fuchsia-500/5 ring-fuchsia-500/20 text-fuchsia-400',
  };
  const cls = accentMap[accent] ?? accentMap.indigo;
  return (
    <div
      className={`rounded-2xl bg-gradient-to-br ${cls} ring-1 p-5 flex flex-col gap-2 hover:scale-[1.02] transition-transform duration-200`}
    >
      {Icon && (
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center bg-white/5 ${cls.split(' ').pop()}`}>
          <Icon className="w-4 h-4" />
        </div>
      )}
      <div className="text-xs font-medium text-gray-400 uppercase tracking-wider mt-1">{label}</div>
      <div className="text-2xl font-bold text-white leading-none">{value}</div>
    </div>
  );
}

export default async function ScanPage({ params }: Props) {
  let scan: any = null;
  let manifest: any = null;
  let fetchError: string | null = null;

  try {
    scan = await scansApi.get(params.scanId);
  } catch (err: any) {
    const msg = String(err?.message ?? err ?? '');
    fetchError = msg || 'Unable to connect to the IBM BOB API.';
  }

  if (scan?.status === 'completed') {
    try {
      manifest = await scansApi.getManifest(params.scanId);
    } catch {
      // manifest is optional
    }
  }

  // API unreachable
  if (fetchError) {
    return (
      <div className="max-w-5xl mx-auto space-y-6">
        <div>
          <h1 className="page-title">Scan Report</h1>
          <p className="text-xs text-gray-600 font-mono mt-1">{params.scanId}</p>
        </div>
        <div className="glass-card p-6 border-red-800/40 bg-red-950/10 rounded-2xl">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-semibold text-red-400 mb-1">Unable to load scan</p>
              <p className="text-xs text-red-300/70 font-mono">{fetchError}</p>
              <p className="text-xs text-gray-500 mt-2">
                Make sure the IBM BOB API is running at{' '}
                <code className="text-gray-400">http://localhost:8000</code>
              </p>
            </div>
          </div>
        </div>
        <Link href="/projects" className="btn-secondary inline-flex text-sm">
          ← Back to Projects
        </Link>
      </div>
    );
  }

  const statusCls = statusColor(scan.status);
  const isActive = scan.status === 'queued' || scan.status === 'running';

  // Language processing
  let processedLangs: any[] = [];
  let totalLangLines = 0;
  if (manifest?.languages?.length > 0) {
    totalLangLines = manifest.languages.reduce((acc: number, l: any) => acc + (l.line_count || 0), 0);
    processedLangs = [...manifest.languages]
      .map((lang: any) => {
        const pct = totalLangLines > 0 ? (lang.line_count / totalLangLines) * 100 : lang.percentage;
        return { ...lang, computedPct: Math.round(pct * 10) / 10, color: languageColor(lang.language) };
      })
      .sort((a: any, b: any) => b.computedPct - a.computedPct || b.line_count - a.line_count);
  }

  // Serialisable manifest for client component (DownloadReportButton)
  const manifestForClient = manifest
    ? {
        total_files: manifest.total_files,
        source_files: manifest.source_files,
        test_files: manifest.test_files,
        configuration_files: manifest.configuration_files,
        total_lines: manifest.total_lines,
        total_bytes: manifest.total_bytes,
        binary_files: manifest.binary_files,
        ignored_files: manifest.ignored_files,
        scan_duration_seconds: manifest.scan_duration_seconds,
        languages: processedLangs.map((l) => ({
          language: l.language,
          file_count: l.file_count,
          line_count: l.line_count,
          computedPct: l.computedPct,
          color: l.color,
        })),
      }
    : null;

  const scanDate = formatDate(scan.started_at || scan.created_at);

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Auto-refresh while scan is active */}
      <ScanPoller scanId={scan.id} status={scan.status} />

      {/* ── Hero Header ─────────────────────────────────────────────── */}
      <div className="relative rounded-3xl overflow-hidden bg-gradient-to-br from-[#0f0c29] via-[#1a1040] to-[#24243e] ring-1 ring-white/10 shadow-2xl p-8">
        {/* decorative blobs */}
        <div className="absolute top-0 right-0 w-72 h-72 bg-purple-600/20 rounded-full blur-3xl -translate-y-1/2 translate-x-1/4 pointer-events-none" />
        <div className="absolute bottom-0 left-0 w-56 h-56 bg-indigo-600/20 rounded-full blur-3xl translate-y-1/2 -translate-x-1/4 pointer-events-none" />

        <div className="relative flex flex-col sm:flex-row sm:items-start sm:justify-between gap-6">
          <div className="flex items-start gap-4">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center flex-shrink-0 shadow-lg shadow-purple-900/40">
              <Cpu className="w-7 h-7 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-3 flex-wrap">
                <h1 className="text-2xl font-bold text-white tracking-tight">Scan Report</h1>
                <span className={cn('badge text-xs px-3 py-1 rounded-full font-semibold', statusCls)}>
                  {scan.status.toUpperCase()}
                </span>
                {isActive && (
                  <span className="flex items-center gap-1.5 text-xs text-blue-300 bg-blue-500/10 px-2 py-1 rounded-full ring-1 ring-blue-500/30">
                    <span className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-pulse" />
                    Live
                  </span>
                )}
              </div>
              <p className="text-xs text-gray-500 font-mono mt-1">{scan.id}</p>
              <p className="text-sm text-gray-400 mt-2">
                IBM BOB automated code analysis · {scanDate}
              </p>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-3 flex-shrink-0">
            {manifest && manifestForClient && (
              <DownloadReportButton
                scan={{
                  id: scan.id,
                  status: scan.status,
                  progress: scan.progress,
                  current_stage: scan.current_stage,
                  started_at: scan.started_at,
                  created_at: scan.created_at,
                  error_message: scan.error_message,
                }}
                manifest={manifestForClient}
              />
            )}
            <Link
              href="/projects"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium
                         bg-white/5 text-gray-300 hover:bg-white/10 hover:text-white
                         ring-1 ring-white/10 transition-all duration-200"
            >
              <ArrowLeft className="w-4 h-4" />
              Projects
            </Link>
          </div>
        </div>

        {/* Progress bar */}
        <div className="relative mt-8">
          <div className="flex items-center justify-between text-xs text-gray-400 mb-2">
            <span>Scan Progress</span>
            <span className="font-mono font-bold text-white">{scan.progress}%</span>
          </div>
          <div className="h-2 bg-white/5 rounded-full overflow-hidden ring-1 ring-white/10">
            <div
              className="h-full rounded-full bg-gradient-to-r from-indigo-500 via-purple-500 to-fuchsia-500 transition-all duration-700 shadow-sm shadow-purple-500/50"
              style={{ width: `${scan.progress}%` }}
            />
          </div>
        </div>

        {/* Quick meta row */}
        <div className="relative mt-6 flex flex-wrap items-center gap-4 text-xs text-gray-400">
          {scan.current_stage && (
            <span className="flex items-center gap-1.5 bg-white/5 px-3 py-1.5 rounded-lg ring-1 ring-white/10">
              <Activity className="w-3 h-3 text-indigo-400" />
              Stage: <span className="text-white font-medium ml-1">{scan.current_stage}</span>
            </span>
          )}
          {scan.started_at && (
            <span className="flex items-center gap-1.5 bg-white/5 px-3 py-1.5 rounded-lg ring-1 ring-white/10">
              <Clock className="w-3 h-3 text-purple-400" />
              Started: <span className="text-white font-medium ml-1">{formatDate(scan.started_at)}</span>
            </span>
          )}
          {manifest?.scan_duration_seconds != null && (
            <span className="flex items-center gap-1.5 bg-white/5 px-3 py-1.5 rounded-lg ring-1 ring-white/10">
              <CheckCircle2 className="w-3 h-3 text-emerald-400" />
              Duration: <span className="text-white font-medium ml-1">{formatDuration(manifest.scan_duration_seconds)}</span>
            </span>
          )}
        </div>
      </div>

      {/* ── Status banners ─────────────────────────────────────────── */}
      {scan.status === 'queued' && (
        <div className="rounded-2xl p-6 bg-amber-950/20 ring-1 ring-amber-500/20 text-center">
          <Activity className="w-10 h-10 text-amber-400 mx-auto mb-3 animate-pulse" />
          <p className="text-sm font-semibold text-amber-300 mb-1">Scan is queued</p>
          <p className="text-xs text-amber-400/60">
            It will start shortly. This page refreshes automatically every 2 seconds.
          </p>
        </div>
      )}

      {scan.status === 'running' && (
        <div className="rounded-2xl p-5 bg-blue-950/20 ring-1 ring-blue-500/20">
          <div className="flex items-center gap-3">
            <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse flex-shrink-0" />
            <p className="text-sm text-blue-300 font-medium">
              Scan in progress — Stage:{' '}
              <span className="font-mono text-blue-200">{scan.current_stage}</span>
              <span className="text-blue-400/50 ml-2 text-xs">(auto-refreshing)</span>
            </p>
          </div>
        </div>
      )}

      {scan.status === 'failed' && (
        <div className="rounded-2xl p-6 bg-red-950/20 ring-1 ring-red-500/20">
          <p className="text-sm font-semibold text-red-400 mb-2">Scan Failed</p>
          <p className="text-xs text-red-300/70 font-mono">
            {scan.error_message ?? 'No error details available.'}
          </p>
        </div>
      )}

      {/* ── Manifest: completed state ────────────────────────────── */}
      {manifest && (
        <>
          {/* ── Stats Grid ──────────────────────────────────────── */}
          <div>
            <h2 className="text-base font-bold text-white mb-4 flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-indigo-400" />
              Repository Statistics
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <StatCard label="Total Files"   value={formatNumber(manifest.total_files)}          icon={Layers}   accent="indigo" />
              <StatCard label="Source Files"  value={formatNumber(manifest.source_files)}         icon={FileCode}  accent="purple" />
              <StatCard label="Test Files"    value={formatNumber(manifest.test_files)}           icon={Activity}  accent="emerald" />
              <StatCard label="Config Files"  value={formatNumber(manifest.configuration_files)}  icon={HardDrive} accent="amber" />
              <StatCard label="Total Lines"   value={formatNumber(manifest.total_lines)}          icon={AlignLeft} accent="sky" />
              <StatCard label="Total Size"    value={formatBytes(manifest.total_bytes)}           icon={HardDrive} accent="teal" />
              <StatCard label="Binary Files"  value={formatNumber(manifest.binary_files)}         icon={Binary}    accent="fuchsia" />
              <StatCard label="Ignored Files" value={formatNumber(manifest.ignored_files)}        icon={FileX}     accent="rose" />
            </div>
          </div>

          {/* ── Language Distribution ────────────────────────────── */}
          {processedLangs.length > 0 && (
            <div className="rounded-2xl bg-gradient-to-b from-[#12111c] to-[#0d0c18] ring-1 ring-white/10 overflow-hidden shadow-xl">
              {/* Header */}
              <div className="px-6 py-4 border-b border-white/5 flex items-center justify-between">
                <h2 className="text-base font-bold text-white flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-purple-400" />
                  Language Distribution
                </h2>
                <span className="text-xs text-gray-400 font-mono bg-white/5 px-3 py-1 rounded-lg">
                  {formatNumber(totalLangLines)} total lines
                </span>
              </div>

              <div className="p-6 space-y-6">
                {/* Multi-segment bar */}
                <div className="h-3 w-full bg-white/5 rounded-full overflow-hidden flex gap-0.5 p-0.5 ring-1 ring-white/10">
                  {processedLangs.map((lang: any) => (
                    <div
                      key={lang.language}
                      className="h-full transition-all duration-700 first:rounded-l-full last:rounded-r-full hover:opacity-80"
                      style={{
                        width: `${Math.max(lang.computedPct, 0.5)}%`,
                        backgroundColor: languageColor(lang.language),
                      }}
                      title={`${lang.language}: ${lang.computedPct.toFixed(1)}% (${formatNumber(lang.line_count)} lines)`}
                    />
                  ))}
                </div>

                {/* Per-language rows */}
                <div className="space-y-3">
                  {processedLangs.map((lang: any) => (
                    <div key={lang.language} className="group">
                      <div className="flex items-center justify-between mb-1.5">
                        <div className="flex items-center gap-2">
                          <div
                            className="w-3 h-3 rounded-full flex-shrink-0 ring-1 ring-black/20"
                            style={{ backgroundColor: languageColor(lang.language) }}
                          />
                          <span className="text-sm font-semibold text-gray-200">{lang.language}</span>
                        </div>
                        <div className="flex items-center gap-4 text-xs text-gray-500">
                          <span>{formatNumber(lang.file_count)} files</span>
                          <span className="font-mono">{formatNumber(lang.line_count)} lines</span>
                          <span
                            className="text-sm font-bold w-12 text-right"
                            style={{ color: languageColor(lang.language) }}
                          >
                            {lang.computedPct.toFixed(1)}%
                          </span>
                        </div>
                      </div>
                      <div className="h-1.5 bg-white/5 rounded-full overflow-hidden ring-1 ring-white/5">
                        <div
                          className="h-full rounded-full transition-all duration-700 group-hover:opacity-80"
                          style={{
                            width: `${lang.computedPct}%`,
                            backgroundColor: languageColor(lang.language),
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* PDF download is handled by DownloadReportButton (opens fresh window) */}
        </>
      )}

      {/* ── Back link ──────────────────────────────────────────── */}
      <div className="pt-2">
        <Link
          href="/projects"
          className="inline-flex items-center gap-1.5 text-xs text-gray-500 hover:text-gray-300 transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          Back to Projects
        </Link>
      </div>
    </div>
  );
}
