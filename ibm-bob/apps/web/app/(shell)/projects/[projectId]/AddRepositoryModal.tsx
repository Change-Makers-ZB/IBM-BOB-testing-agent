'use client';

import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { useRouter } from 'next/navigation';
import { Plus, X, GitBranch, Loader2, FolderOpen, Info } from 'lucide-react';
import { repositoriesApi } from '@/lib/api';

interface Props {
  projectId: string;
}

export default function AddRepositoryModal({ projectId }: Props) {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const [name, setName] = useState('');
  const [localPath, setLocalPath] = useState('');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !localPath.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const repo = await repositoriesApi.create(projectId, {
        name: name.trim(),
        description: description.trim() || undefined,
        source_type: 'local_directory',
        local_path: localPath.trim(),
      });

      setOpen(false);
      setName('');
      setLocalPath('');
      setDescription('');
      router.push(`/repositories/${repo.id}`);
      router.refresh();
    } catch (err: any) {
      console.error('Repository registration failed:', err);
      setError(err?.message || 'Failed to register repository');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    if (loading) return;
    setOpen(false);
    setName('');
    setLocalPath('');
    setDescription('');
    setError(null);
  };

  const modalContent = open ? (
    <div
      className="fixed inset-0 z-[9999] flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-fadeIn"
      onClick={handleClose}
    >
      <div
        className="relative w-full max-w-lg rounded-2xl bg-gray-900 border border-gray-700/80 shadow-2xl shadow-black/90 p-6 space-y-5"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-gray-800 pb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-purple-600/20 ring-1 ring-purple-500/40 flex items-center justify-center flex-shrink-0">
              <GitBranch className="w-5 h-5 text-purple-400" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">Add Repository</h2>
              <p className="text-xs text-gray-400">Register a local codebase for AI logic & code scanning</p>
            </div>
          </div>
          <button
            onClick={handleClose}
            disabled={loading}
            className="text-gray-400 hover:text-white transition-colors p-1.5 rounded-lg hover:bg-gray-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleCreate} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-gray-300 mb-1.5">
              Repository Name <span className="text-red-400">*</span>
            </label>
            <input
              id="repo-name-input"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. backend-api or ibm-bob"
              disabled={loading}
              autoFocus
              className="w-full px-3.5 py-2.5 rounded-xl bg-gray-800/90 border border-gray-700 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 disabled:opacity-50 transition-all shadow-inner"
              required
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-gray-300 mb-1.5">
              Local Directory Path <span className="text-red-400">*</span>
            </label>
            <div className="relative">
              <FolderOpen className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
              <input
                id="repo-path-input"
                type="text"
                value={localPath}
                onChange={(e) => setLocalPath(e.target.value)}
                placeholder="e.g. D:\Projects\my-app  or  /home/user/my-app"
                disabled={loading}
                className="w-full pl-10 pr-3.5 py-2.5 rounded-xl bg-gray-800/90 border border-gray-700 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 disabled:opacity-50 font-mono transition-all shadow-inner"
                required
              />
            </div>
            <p className="text-[11px] text-gray-400 mt-1">
              Provide the full absolute path to the repository directory on your system.
            </p>
          </div>

          <div>
            <label className="block text-xs font-semibold text-gray-300 mb-1.5">
              Description <span className="text-gray-500 font-normal">(optional)</span>
            </label>
            <input
              id="repo-description-input"
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="What does this repository contain?"
              disabled={loading}
              className="w-full px-3.5 py-2.5 rounded-xl bg-gray-800/90 border border-gray-700 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 disabled:opacity-50 transition-all shadow-inner"
            />
          </div>

          {/* Info Badge */}
          <div className="flex items-start gap-2.5 p-3 rounded-xl bg-purple-950/40 border border-purple-800/40 text-xs text-purple-300 leading-relaxed">
            <Info className="w-4 h-4 text-purple-400 flex-shrink-0 mt-0.5" />
            <span>
              <strong>Local Directory Source Engine</strong> is enabled. Path structure and files will be safely scanned locally.
            </span>
          </div>

          {error && (
            <div className="p-3 rounded-xl bg-red-950/40 border border-red-800/40 text-xs text-red-300">
              ⚠ {error}
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-3 pt-3 border-t border-gray-800">
            <button
              type="button"
              onClick={handleClose}
              disabled={loading}
              className="flex-1 px-4 py-2.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-sm text-gray-300 font-semibold transition-all disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              id="add-repository-submit"
              type="submit"
              disabled={loading || !name.trim() || !localPath.trim()}
              className="flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 disabled:opacity-50 disabled:cursor-not-allowed text-sm text-white font-semibold shadow-lg shadow-brand-900/40 transition-all active:scale-95"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Registering…
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4" />
                  Register Repository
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
        id="add-repository-btn"
        onClick={() => setOpen(true)}
        className="flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-sm font-medium transition-all duration-200 shadow-lg shadow-brand-900/30 hover:shadow-brand-700/40 active:scale-95 flex-shrink-0"
      >
        <Plus className="w-4 h-4" />
        Add Repository
      </button>

      {mounted && modalContent && createPortal(modalContent, document.body)}
    </>
  );
}
