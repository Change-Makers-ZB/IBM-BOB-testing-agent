import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { GitBranch, Activity, Play, BarChart3 } from 'lucide-react';
import { repositoriesApi, scansApi } from '@/lib/api';
import { formatDate, statusColor, cn, formatNumber, formatBytes, languageColor } from '@/lib/utils';
import TriggerScanButton from './TriggerScanButton';

export const dynamic = 'force-dynamic';

interface Props {
  params: { repositoryId: string };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  try {
    const repo = await repositoriesApi.get(params.repositoryId);
    return { title: `${repo.name} — IBM BOB` };
  } catch {
    return { title: 'Repository — IBM BOB' };
  }
}

export default async function RepositoryPage({ params }: Props) {
  let repo: any;
  let recentScans: any[] = [];
  let latestManifest: any = null;
  let latestCompletedScan: any = null;

  try {
    repo = await repositoriesApi.get(params.repositoryId);
  } catch {
    notFound();
  }

  try {
    const scanRes = await scansApi.listByRepository(params.repositoryId, 10, 0);
    recentScans = scanRes.items || [];
    latestCompletedScan = recentScans.find((s) => s.status === 'completed');
    if (latestCompletedScan) {
      try {
        latestManifest = await scansApi.getManifest(latestCompletedScan.id);
      } catch {
        // Manifest optional fallback
      }
    }
  } catch {
    // Fall back gracefully if scans query fails
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500">
        <Link href="/projects" className="hover:text-gray-300 transition-colors">Projects</Link>
        <span>/</span>
        <Link href={`/projects/${repo.project_id}`} className="hover:text-gray-300 transition-colors">Project</Link>
        <span>/</span>
        <span className="text-gray-300">{repo.name}</span>
      </div>

      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-xl bg-purple-600/20 ring-1 ring-purple-500/30 flex items-center justify-center flex-shrink-0">
            <GitBranch className="w-6 h-6 text-purple-400" />
          </div>
          <div>
            <h1 className="page-title">{repo.name}</h1>
            {repo.description && (
              <p className="text-sm text-gray-400 mt-1">{repo.description}</p>
            )}
            <div className="flex flex-wrap items-center gap-3 mt-2">
              <span className="badge text-xs text-purple-400 bg-purple-400/10 ring-purple-400/30">
                {repo.source_type}
              </span>
              {repo.local_path && (
                <span className="text-xs text-gray-500 font-mono truncate max-w-xs">
                  {repo.local_path}
                </span>
              )}
            </div>
          </div>
        </div>
        {/* Run Scan Button */}
        <TriggerScanButton repositoryId={repo.id} />
      </div>

      {/* Info Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-4">
          <div className="stat-label mb-1">Total Scans</div>
          <div className="stat-value">{repo.scan_count}</div>
        </div>
        <div className="glass-card p-4">
          <div className="stat-label mb-1">Source Type</div>
          <div className="text-sm font-medium text-white capitalize">
            {repo.source_type.replace('_', ' ')}
          </div>
        </div>
        <div className="glass-card p-4">
          <div className="stat-label mb-1">Created</div>
          <div className="text-sm font-medium text-white">{formatDate(repo.created_at)}</div>
        </div>
        <div className="glass-card p-4">
          <div className="stat-label mb-1">Repository ID</div>
          <div className="text-xs text-gray-400 font-mono">{String(repo.id).substring(0, 8)}…</div>
        </div>
      </div>

      {/* Latest Scan Analysis Summary (Displayed Automatically On Page Load) */}
      {latestManifest && (
        <div className="space-y-6">
          <div className="glass-card overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-800/60 flex items-center justify-between">
              <h2 className="section-title flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-brand-400" />
                Latest Scan Analysis Results
              </h2>
              <Link
                href={`/scans/${latestCompletedScan.id}`}
                className="text-xs text-brand-400 hover:text-brand-300 font-medium"
              >
                View Full Scan Report →
              </Link>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-0 divide-x divide-y divide-gray-800/40">
              {[
                { label: 'Total Files', value: formatNumber(latestManifest.total_files) },
                { label: 'Source Files', value: formatNumber(latestManifest.source_files) },
                { label: 'Test Files', value: formatNumber(latestManifest.test_files) },
                { label: 'Config Files', value: formatNumber(latestManifest.configuration_files) },
                { label: 'Total Lines', value: formatNumber(latestManifest.total_lines) },
                { label: 'Total Size', value: formatBytes(latestManifest.total_bytes) },
                { label: 'Binary Files', value: formatNumber(latestManifest.binary_files) },
                { label: 'Ignored Files', value: formatNumber(latestManifest.ignored_files) },
              ].map(({ label, value }) => (
                <div key={label} className="p-5">
                  <div className="stat-label mb-1.5">{label}</div>
                  <div className="text-xl font-bold text-white">{value}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Languages Distribution */}
          {latestManifest.languages?.length > 0 && (() => {
            const totalLines = latestManifest.languages.reduce((acc: number, l: any) => acc + (l.line_count || 0), 0);
            const processedLangs = [...latestManifest.languages].map((lang: any) => {
              const pct = totalLines > 0 ? (lang.line_count / totalLines) * 100 : lang.percentage;
              return { ...lang, computedPct: Math.round(pct * 10) / 10 };
            }).sort((a: any, b: any) => b.computedPct - a.computedPct || b.line_count - a.line_count);

            return (
              <div className="glass-card overflow-hidden">
                <div className="px-6 py-4 border-b border-gray-800/60 flex items-center justify-between">
                  <h2 className="section-title">Language Distribution</h2>
                  <span className="text-xs text-gray-400 font-mono">
                    {formatNumber(totalLines)} Total Lines
                  </span>
                </div>
                <div className="p-6">
                  {/* Top multi-segment progress bar */}
                  <div className="h-2.5 w-full bg-gray-800 rounded-full overflow-hidden flex mb-6 p-0.5 gap-0.5 shadow-inner">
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

                  <div className="space-y-3">
                    {processedLangs.map((lang: any) => (
                      <div key={lang.language}>
                        <div className="flex items-center justify-between mb-1">
                          <div className="flex items-center gap-2">
                            <div
                              className="w-3 h-3 rounded-full flex-shrink-0 shadow-sm"
                              style={{ backgroundColor: languageColor(lang.language) }}
                            />
                            <span className="text-sm font-semibold text-gray-200">
                              {lang.language}
                            </span>
                          </div>
                          <div className="flex items-center gap-4 text-xs text-gray-400">
                            <span>{formatNumber(lang.file_count)} files</span>
                            <span className="font-mono">{formatNumber(lang.line_count)} lines</span>
                            <span className="text-white font-bold w-12 text-right">
                              {lang.computedPct.toFixed(1)}%
                            </span>
                          </div>
                        </div>
                        <div className="h-1.5 bg-gray-800/80 rounded-full overflow-hidden">
                          <div
                            className="h-full rounded-full transition-all duration-700"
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
            );
          })()}
        </div>
      )}

      {/* Recent Scans History */}
      {recentScans.length > 0 && (
        <div className="glass-card overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-800/60 flex items-center justify-between">
            <h2 className="section-title flex items-center gap-2">
              <Activity className="w-4 h-4 text-brand-400" />
              Scan History
            </h2>
            <TriggerScanButton repositoryId={repo.id} />
          </div>
          <div className="divide-y divide-gray-800/40">
            {recentScans.map((scan) => (
              <Link
                key={scan.id}
                href={`/scans/${scan.id}`}
                className="flex items-center justify-between px-6 py-4 table-row-hover group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-gray-800/60 flex items-center justify-center">
                    <Play className="w-4 h-4 text-green-400" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-white group-hover:text-brand-300 transition-colors font-mono">
                        {scan.id.substring(0, 8)}…
                      </span>
                      <span className={cn('badge text-xs', statusColor(scan.status))}>
                        {scan.status.toUpperCase()}
                      </span>
                    </div>
                    <div className="text-xs text-gray-500 mt-0.5">
                      Stage: {scan.current_stage || 'queued'} · Progress: {scan.progress}%
                    </div>
                  </div>
                </div>
                <div className="text-right text-xs text-gray-500">
                  {formatDate(scan.created_at)}
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {/* No Scans Empty State */}
      {repo.scan_count === 0 && recentScans.length === 0 && (
        <div className="glass-card p-12 text-center">
          <Activity className="w-10 h-10 text-gray-700 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-gray-300 mb-2">No scans yet</h3>
          <p className="text-sm text-gray-500 mb-6">
            Start a scan to analyze this repository's structure, languages, and files.
          </p>
          <TriggerScanButton repositoryId={repo.id} />
        </div>
      )}
    </div>
  );
}
