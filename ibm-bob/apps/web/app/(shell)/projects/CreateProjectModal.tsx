'use client';

import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { useRouter } from 'next/navigation';
import { Plus, X, FolderGit2, Loader2, Sparkles, Tag, Info } from 'lucide-react';
import { projectsApi } from '@/lib/api';

const PRESETS = [
  { label: '⚡ Web App', prefix: 'Web Platform' },
  { label: '⚙ Backend API', prefix: 'Backend API Service' },
  { label: '🤖 AI Agent / ML', prefix: 'AI Intelligence Engine' },
  { label: '📦 Fullstack System', prefix: 'Fullstack Platform' },
];

export default function CreateProjectModal() {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const project = await projectsApi.create({
        name: name.trim(),
        description: description.trim() || undefined,
      });

      setOpen(false);
      setName('');
      setDescription('');
      router.push(`/projects/${project.id}`);
      router.refresh();
    } catch (err: any) {
      console.error('Project creation failed:', err);
      setError(err?.message || 'Unable to reach IBM BOB API. Ensure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    if (loading) return;
    setOpen(false);
    setName('');
    setDescription('');
    setError(null);
  };

  const handlePresetSelect = (presetPrefix: string) => {
    if (!name) {
      setName(presetPrefix);
    } else {
      setName(`${name} — ${presetPrefix}`);
    }
  };

  const modalContent = open ? (
    <div
      className="fixed inset-0 z-[9999] flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-fadeIn"
      onClick={handleClose}
    >
      <div
        className="relative w-full max-w-lg rounded-3xl bg-slate-900 border border-slate-700/80 shadow-2xl shadow-purple-950/40 p-6 md:p-8 space-y-6 overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Ambient Top Glow */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-brand-500/10 rounded-full blur-3xl pointer-events-none -mr-16 -mt-16" />

        {/* Header */}
        <div className="flex items-start justify-between border-b border-slate-800 pb-5 relative z-10">
          <div className="flex items-center gap-3.5">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-brand-500/20 to-purple-500/20 ring-1 ring-brand-500/40 flex items-center justify-center text-brand-400 flex-shrink-0 shadow-lg shadow-brand-950/40">
              <FolderGit2 className="w-6 h-6 text-brand-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white tracking-tight flex items-center gap-2">
                Create New Project
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Set up a workspace container to aggregate and analyze software repositories.
              </p>
            </div>
          </div>
          <button
            onClick={handleClose}
            disabled={loading}
            className="text-slate-400 hover:text-white transition-colors p-1.5 rounded-xl hover:bg-slate-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleCreate} className="space-y-5 relative z-10">
          {/* Preset Quick Suggestions */}
          <div className="space-y-2">
            <label className="block text-xs font-semibold text-slate-400 flex items-center gap-1.5">
              <Tag className="w-3.5 h-3.5 text-brand-400" /> Quick Project Category Suggestions
            </label>
            <div className="flex flex-wrap gap-2">
              {PRESETS.map((preset) => (
                <button
                  key={preset.label}
                  type="button"
                  onClick={() => handlePresetSelect(preset.prefix)}
                  className="px-2.5 py-1.5 rounded-xl bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700 text-xs text-slate-300 font-medium transition-all hover:text-white hover:border-brand-500/40 active:scale-95"
                >
                  {preset.label}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-200 mb-1.5">
              Project Name <span className="text-red-400">*</span>
            </label>
            <div className="relative">
              <FolderGit2 className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none" />
              <input
                id="project-name-input"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Aginiverse or E-Commerce Core"
                disabled={loading}
                autoFocus
                className="w-full pl-10 pr-4 py-3 rounded-2xl bg-slate-800/90 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-brand-500/50 focus:border-brand-500 disabled:opacity-50 transition-all shadow-inner font-medium"
                required
                minLength={1}
                maxLength={255}
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-200 mb-1.5">
              Description <span className="text-slate-500 font-normal">(optional)</span>
            </label>
            <textarea
              id="project-description-input"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe the purpose, architecture, or scope of this project…"
              disabled={loading}
              rows={3}
              className="w-full px-4 py-3 rounded-2xl bg-slate-800/90 border border-slate-700 text-sm text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-brand-500/50 focus:border-brand-500 disabled:opacity-50 resize-none transition-all shadow-inner"
            />
          </div>

          {/* Info Banner */}
          <div className="flex items-start gap-2.5 p-3.5 rounded-2xl bg-brand-950/40 border border-brand-800/30 text-xs text-brand-300 leading-relaxed">
            <Info className="w-4 h-4 text-brand-400 flex-shrink-0 mt-0.5" />
            <span>
              Projects hold multiple code repositories to aggregate total line counts, language distributions, and structural dependencies across your codebase.
            </span>
          </div>

          {/* Error */}
          {error && (
            <div className="p-3.5 rounded-2xl bg-red-950/40 border border-red-800/40 text-xs text-red-300 font-medium">
              ⚠ {error}
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-3 pt-3 border-t border-slate-800">
            <button
              type="button"
              onClick={handleClose}
              disabled={loading}
              className="flex-1 px-4 py-3 rounded-2xl bg-slate-800 hover:bg-slate-700 text-sm text-slate-300 font-semibold transition-all disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              id="create-project-submit"
              type="submit"
              disabled={loading || !name.trim()}
              className="flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-2xl bg-gradient-to-r from-brand-600 to-purple-600 hover:from-brand-500 hover:to-purple-500 disabled:opacity-50 disabled:cursor-not-allowed text-sm text-white font-bold shadow-xl shadow-brand-900/40 transition-all active:scale-[0.98]"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Creating…
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4" />
                  Create Project
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  ) : null;

  return (
    <>
      <button
        id="create-project-btn"
        onClick={() => setOpen(true)}
        className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-brand-600 to-purple-600 hover:from-brand-500 hover:to-purple-500 text-white text-sm font-semibold transition-all duration-200 shadow-lg shadow-brand-900/30 hover:shadow-brand-700/40 active:scale-95 flex-shrink-0"
      >
        <Plus className="w-4 h-4" />
        New Project
      </button>

      {mounted && modalContent && createPortal(modalContent, document.body)}
    </>
  );
}
