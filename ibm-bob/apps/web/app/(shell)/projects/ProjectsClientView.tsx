'use client';

import { useState } from 'react';
import Link from 'next/link';
import {
  FolderGit2,
  GitBranch,
  Search,
  LayoutGrid,
  List,
  Clock,
  ArrowRight,
  Sparkles,
  Layers,
  Activity,
  Calendar,
} from 'lucide-react';
import { formatDate } from '@/lib/utils';
import CreateProjectModal from './CreateProjectModal';

interface Props {
  initialProjects: any[];
  total: number;
  error?: string | null;
}

export default function ProjectsClientView({ initialProjects, total, error }: Props) {
  const [search, setSearch] = useState('');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  const filteredProjects = initialProjects.filter((p) => {
    const q = search.toLowerCase().trim();
    if (!q) return true;
    return (
      p.name?.toLowerCase().includes(q) ||
      p.description?.toLowerCase().includes(q) ||
      p.id?.toLowerCase().includes(q)
    );
  });

  const totalReposSum = initialProjects.reduce(
    (acc, p) => acc + (p.repository_count || 0),
    0
  );

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header & Hero Section */}
      <div className="glass-card p-6 md:p-8 border border-gray-800/80 bg-gradient-to-br from-slate-900/90 via-gray-900/90 to-slate-950/90 shadow-2xl relative overflow-hidden">
        {/* Background glow */}
        <div className="absolute top-0 right-0 w-96 h-96 bg-brand-500/10 rounded-full blur-3xl pointer-events-none -mr-20 -mt-20" />
        <div className="absolute bottom-0 left-0 w-80 h-80 bg-purple-500/10 rounded-full blur-3xl pointer-events-none -ml-20 -mb-20" />

        <div className="relative z-10 space-y-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="space-y-1.5">
              <div className="flex items-center gap-2.5">
                <span className="px-2.5 py-1 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-400 text-xs font-semibold uppercase tracking-wider flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5" /> Intelligence Workspaces
                </span>
              </div>
              <h1 className="text-3xl font-extrabold text-white tracking-tight">
                Software Projects
              </h1>
              <p className="text-sm text-gray-400 max-w-xl leading-relaxed">
                Organize, analyze, and monitor your repositories. Track language distribution, logic metrics, and test coverage across project containers.
              </p>
            </div>
            <CreateProjectModal />
          </div>

          {/* Key Metrics Bar */}
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-4 border-t border-gray-800/60">
            <div className="flex items-center gap-3.5 p-3.5 rounded-xl bg-gray-900/60 border border-gray-800/70">
              <div className="w-10 h-10 rounded-xl bg-brand-500/10 border border-brand-500/30 flex items-center justify-center text-brand-400 flex-shrink-0">
                <FolderGit2 className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium">Total Projects</div>
                <div className="text-lg font-bold text-white">{total}</div>
              </div>
            </div>

            <div className="flex items-center gap-3.5 p-3.5 rounded-xl bg-gray-900/60 border border-gray-800/70">
              <div className="w-10 h-10 rounded-xl bg-purple-500/10 border border-purple-500/30 flex items-center justify-center text-purple-400 flex-shrink-0">
                <GitBranch className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium">Repositories</div>
                <div className="text-lg font-bold text-white">{totalReposSum}</div>
              </div>
            </div>

            <div className="col-span-2 sm:col-span-1 flex items-center gap-3.5 p-3.5 rounded-xl bg-gray-900/60 border border-gray-800/70">
              <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400 flex-shrink-0">
                <Activity className="w-5 h-5" />
              </div>
              <div>
                <div className="text-xs text-gray-400 font-medium font-sans">Engine Status</div>
                <div className="text-xs font-bold text-emerald-400 flex items-center gap-1.5 mt-0.5">
                  <span className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
                  Ready to Scan
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* API Error Alert */}
      {error && (
        <div className="glass-card p-4 border-red-800/40 bg-red-950/20 text-xs text-red-300 flex items-center gap-2">
          <span>⚠</span>
          <span>
            Unable to connect to IBM BOB API. Ensure backend server is running at{' '}
            <code className="text-red-200">http://localhost:8000</code>
          </span>
        </div>
      )}

      {/* Controls Bar: Search & View Toggle */}
      {initialProjects.length > 0 && (
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          {/* Search Box */}
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search projects by name, ID, or description…"
              className="w-full pl-10 pr-4 py-2 rounded-xl bg-gray-900/80 border border-gray-800 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-brand-500/40 focus:border-brand-500/50 transition-all"
            />
            {search && (
              <button
                onClick={() => setSearch('')}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-500 hover:text-gray-300"
              >
                Clear
              </button>
            )}
          </div>

          {/* View Mode Toggle */}
          <div className="flex items-center gap-1 bg-gray-900/80 border border-gray-800 p-1 rounded-xl self-end sm:self-auto">
            <button
              onClick={() => setViewMode('grid')}
              className={`p-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors ${
                viewMode === 'grid'
                  ? 'bg-gray-800 text-white shadow-sm'
                  : 'text-gray-400 hover:text-gray-200'
              }`}
              title="Grid View"
            >
              <LayoutGrid className="w-4 h-4" />
              <span className="hidden sm:inline">Grid</span>
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`p-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors ${
                viewMode === 'list'
                  ? 'bg-gray-800 text-white shadow-sm'
                  : 'text-gray-400 hover:text-gray-200'
              }`}
              title="List View"
            >
              <List className="w-4 h-4" />
              <span className="hidden sm:inline">List</span>
            </button>
          </div>
        </div>
      )}

      {/* Empty State */}
      {initialProjects.length === 0 && !error && (
        <div className="glass-card p-16 text-center space-y-5 border border-gray-800/80 shadow-2xl">
          <div className="w-16 h-16 rounded-2xl bg-brand-600/10 border border-brand-500/30 flex items-center justify-center mx-auto text-brand-400 shadow-xl shadow-brand-900/20">
            <FolderGit2 className="w-8 h-8" />
          </div>
          <div className="space-y-1.5 max-w-sm mx-auto">
            <h3 className="text-xl font-bold text-white">No projects created yet</h3>
            <p className="text-sm text-gray-400">
              Create your first project container to group repositories and run AI architecture scans.
            </p>
          </div>
          <div className="pt-2 flex justify-center">
            <CreateProjectModal />
          </div>
        </div>
      )}

      {/* Search No Results */}
      {initialProjects.length > 0 && filteredProjects.length === 0 && (
        <div className="glass-card p-12 text-center text-gray-400 space-y-3">
          <Layers className="w-10 h-10 text-gray-600 mx-auto" />
          <p className="text-sm font-semibold text-gray-300">No projects match "{search}"</p>
          <button
            onClick={() => setSearch('')}
            className="text-xs text-brand-400 hover:underline"
          >
            Clear search filter
          </button>
        </div>
      )}

      {/* Grid View Rendering */}
      {viewMode === 'grid' && filteredProjects.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredProjects.map((project) => (
            <Link
              key={project.id}
              href={`/projects/${project.id}`}
              className="glass-card p-6 border border-gray-800/80 hover:border-brand-500/40 bg-gradient-to-b from-gray-900/80 to-slate-900/90 transition-all duration-300 hover:-translate-y-1 hover:shadow-xl hover:shadow-brand-900/20 group flex flex-col justify-between space-y-4"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="w-12 h-12 rounded-xl bg-brand-600/20 border border-brand-500/30 flex items-center justify-center text-brand-400 flex-shrink-0 group-hover:bg-brand-500 group-hover:text-white transition-all shadow-md">
                    <FolderGit2 className="w-6 h-6" />
                  </div>
                  <span className="badge text-[11px] font-semibold text-purple-400 bg-purple-950/60 ring-1 ring-purple-800/50 flex items-center gap-1.5">
                    <GitBranch className="w-3 h-3" />
                    {project.repository_count}{' '}
                    {project.repository_count === 1 ? 'Repo' : 'Repos'}
                  </span>
                </div>

                <div className="space-y-1">
                  <h2 className="text-lg font-bold text-white group-hover:text-brand-300 transition-colors flex items-center gap-1.5">
                    {project.name}
                    <ArrowRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-all text-brand-400 -translate-x-1 group-hover:translate-x-0" />
                  </h2>
                  <div className="min-h-[2.5rem] flex items-center">
                    {project.description ? (
                      <p className="text-xs text-gray-300 leading-relaxed line-clamp-2">
                        {project.description}
                      </p>
                    ) : (
                      <p className="text-xs text-gray-500 italic">No description provided</p>
                    )}
                  </div>
                </div>
              </div>

              <div className="pt-3 border-t border-gray-800/60 flex items-center justify-between text-xs text-gray-500 font-mono">
                <span className="bg-gray-950/60 border border-gray-800 px-2 py-0.5 rounded text-[11px] truncate max-w-[150px]">
                  {project.id.substring(0, 8)}…
                </span>
                <span className="flex items-center gap-1 text-gray-400 font-sans">
                  <Calendar className="w-3 h-3" />
                  {formatDate(project.created_at)}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}

      {/* List View Rendering */}
      {viewMode === 'list' && filteredProjects.length > 0 && (
        <div className="glass-card overflow-hidden border border-gray-800/80 shadow-xl">
          <div className="divide-y divide-gray-800/50">
            {filteredProjects.map((project) => (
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
                      <p className="text-xs text-gray-400 truncate max-w-lg">
                        {project.description}
                      </p>
                    )}
                    <div className="text-[11px] text-gray-500 font-mono">
                      {project.id}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-6 text-right flex-shrink-0">
                  <div className="flex items-center gap-1.5 text-purple-400 bg-purple-950/40 ring-1 ring-purple-800/40 px-2.5 py-1 rounded-full text-xs font-semibold">
                    <GitBranch className="w-3.5 h-3.5" />
                    <span>{project.repository_count} repos</span>
                  </div>
                  <div className="text-xs text-gray-400 hidden md:block font-sans">
                    {formatDate(project.created_at)}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
