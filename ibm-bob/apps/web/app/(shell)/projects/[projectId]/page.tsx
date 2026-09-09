import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { GitBranch, Clock, FolderGit2, Folder, ArrowRight, Activity, Calendar, Hash } from 'lucide-react';
import { projectsApi, repositoriesApi } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import AddRepositoryModal from './AddRepositoryModal';
import TriggerScanButton from '../../repositories/[repositoryId]/TriggerScanButton';

export const dynamic = 'force-dynamic';

interface Props {
  params: { projectId: string };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  try {
    const project = await projectsApi.get(params.projectId);
    return { title: `${project.name} — IBM BOB` };
  } catch {
    return { title: 'Project — IBM BOB' };
  }
}

export default async function ProjectDetailPage({ params }: Props) {
  let project: any;
  let repos = { items: [] as any[], total: 0 };

  try {
    [project, repos] = await Promise.all([
      projectsApi.get(params.projectId),
      repositoriesApi.listByProject(params.projectId),
    ]);
  } catch {
    notFound();
  }

  const totalScans = repos.items.reduce((acc: number, r: any) => acc + (r.scan_count || 0), 0);

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-400">
        <Link href="/projects" className="hover:text-gray-200 transition-colors">Projects</Link>
        <span>/</span>
        <span className="text-white font-medium">{project.name}</span>
      </div>

      {/* Hero Header Card */}
      <div className="glass-card p-6 border border-gray-800/80 bg-gradient-to-br from-gray-900/90 via-slate-900/80 to-gray-900/90 shadow-xl space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
          <div className="flex items-start gap-4">
            <div className="w-14 h-14 rounded-2xl bg-brand-600/20 ring-1 ring-brand-500/40 flex items-center justify-center flex-shrink-0 shadow-lg shadow-brand-900/20">
              <FolderGit2 className="w-7 h-7 text-brand-400" />
            </div>
            <div className="space-y-1">
              <div className="flex items-center gap-3 flex-wrap">
                <h1 className="text-2xl font-bold text-white tracking-tight">{project.name}</h1>
                <span className="badge text-xs bg-brand-500/10 text-brand-400 ring-brand-500/30">
                  Project
                </span>
              </div>
              {project.description ? (
                <p className="text-sm text-gray-300 max-w-2xl leading-relaxed">{project.description}</p>
              ) : (
                <p className="text-xs text-gray-500 italic">No description provided for this project.</p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href={`/projects/${project.id}/phases`}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white text-xs font-bold transition-all shadow-md shadow-cyan-900/30"
            >
              <Activity className="w-4 h-4" />
              Phase Reports (1-18)
            </Link>
            <AddRepositoryModal projectId={project.id} />
          </div>
        </div>

        {/* Project Meta Metrics Bar */}
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-4 border-t border-gray-800/60">
          <div className="flex items-center gap-3 p-3 rounded-xl bg-gray-800/40 border border-gray-800/60">
            <div className="w-8 h-8 rounded-lg bg-purple-500/10 flex items-center justify-center text-purple-400">
              <GitBranch className="w-4 h-4" />
            </div>
            <div>
              <div className="text-xs text-gray-400">Repositories</div>
              <div className="text-sm font-bold text-white">{repos.total}</div>
            </div>
          </div>

          <div className="flex items-center gap-3 p-3 rounded-xl bg-gray-800/40 border border-gray-800/60">
            <div className="w-8 h-8 rounded-lg bg-blue-500/10 flex items-center justify-center text-blue-400">
              <Activity className="w-4 h-4" />
            </div>
            <div>
              <div className="text-xs text-gray-400 font-medium">Total Scans</div>
              <div className="text-sm font-bold text-white">{totalScans}</div>
            </div>
          </div>

          <div className="col-span-2 sm:col-span-1 flex items-center gap-3 p-3 rounded-xl bg-gray-800/40 border border-gray-800/60">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 flex items-center justify-center text-emerald-400">
              <Calendar className="w-4 h-4" />
            </div>
            <div>
              <div className="text-xs text-gray-400 font-medium">Created</div>
              <div className="text-xs font-semibold text-white">{formatDate(project.created_at)}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Repositories List Card */}
      <div className="glass-card overflow-hidden border border-gray-800/80 shadow-xl">
        <div className="px-6 py-4 border-b border-gray-800/60 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <GitBranch className="w-5 h-5 text-purple-400" />
            <h2 className="text-base font-semibold text-white">Project Repositories</h2>
            <span className="ml-1 text-xs font-medium text-purple-300 bg-purple-950/60 ring-1 ring-purple-800/50 px-2 py-0.5 rounded-full">
              {repos.total}
            </span>
          </div>
          <AddRepositoryModal projectId={project.id} />
        </div>

        {repos.items.length === 0 ? (
          <div className="px-6 py-16 text-center space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-gray-800/60 border border-gray-700 flex items-center justify-center mx-auto text-gray-400">
              <GitBranch className="w-6 h-6" />
            </div>
            <div className="space-y-1">
              <h3 className="text-base font-semibold text-gray-200">No repositories registered</h3>
              <p className="text-xs text-gray-400 max-w-md mx-auto">
                Add a repository folder path to begin scanning code logic, language distribution, and architecture intelligence.
              </p>
            </div>
            <div className="pt-2 flex justify-center">
              <AddRepositoryModal projectId={project.id} />
            </div>
          </div>
        ) : (
          <div className="divide-y divide-gray-800/60">
            {repos.items.map((repo: any) => (
              <div
                key={repo.id}
                className="p-5 hover:bg-gray-800/40 transition-colors group space-y-3"
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  {/* Left: Info */}
                  <div className="space-y-1.5 min-w-0">
                    <div className="flex items-center gap-3 flex-wrap">
                      <Link
                        href={`/repositories/${repo.id}`}
                        className="text-base font-bold text-white group-hover:text-brand-300 transition-colors flex items-center gap-1.5"
                      >
                        {repo.name}
                        <ArrowRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-all text-brand-400 -translate-x-1 group-hover:translate-x-0" />
                      </Link>
                      <span className="badge text-[11px] font-semibold text-purple-400 bg-purple-400/10 ring-purple-400/30 uppercase tracking-wider">
                        {repo.source_type?.replace('_', ' ') || 'LOCAL DIRECTORY'}
                      </span>
                    </div>

                    {repo.description && (
                      <p className="text-xs text-gray-300 leading-relaxed">{repo.description}</p>
                    )}

                    <div className="flex items-center gap-2 text-xs text-gray-400 font-mono bg-gray-950/60 border border-gray-800 px-3 py-1.5 rounded-lg w-fit max-w-full overflow-hidden">
                      <Folder className="w-3.5 h-3.5 text-yellow-500 flex-shrink-0" />
                      <span className="truncate" title={repo.local_path || repo.remote_url}>
                        {repo.local_path || repo.remote_url || 'No path configured'}
                      </span>
                    </div>
                  </div>

                  {/* Right: Actions & Scan Stats */}
                  <div className="flex items-center gap-4 flex-shrink-0 self-end sm:self-center">
                    <div className="text-right hidden md:block">
                      <div className="text-sm font-bold text-white">{repo.scan_count}</div>
                      <div className="text-[11px] text-gray-500">Scans Run</div>
                    </div>

                    <div className="flex items-center gap-2">
                      <TriggerScanButton repositoryId={repo.id} />
                      <Link
                        href={`/repositories/${repo.id}`}
                        className="px-3 py-2 rounded-xl bg-gray-800 hover:bg-gray-700 text-xs text-gray-200 font-medium transition-all"
                      >
                        Details
                      </Link>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
