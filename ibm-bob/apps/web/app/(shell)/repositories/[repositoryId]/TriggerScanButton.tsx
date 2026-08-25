'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Play, Loader2 } from 'lucide-react';
import { scansApi } from '@/lib/api';

interface Props {
  repositoryId: string;
}

export default function TriggerScanButton({ repositoryId }: Props) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleScan = async () => {
    setLoading(true);
    setError(null);

    try {
      const scan = await scansApi.create(repositoryId);
      router.push(`/scans/${scan.id}`);
      router.refresh();
    } catch (err: any) {
      console.error('Scan trigger failed:', err);
      setError(err?.message || 'Failed to trigger scan');
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-end gap-1">
      <button
        id="trigger-scan-btn"
        onClick={handleScan}
        disabled={loading}
        className="flex items-center gap-2 px-4 py-2 rounded-xl bg-green-700 hover:bg-green-600 disabled:opacity-60 disabled:cursor-not-allowed text-white text-sm font-medium transition-all duration-200 shadow-lg shadow-green-900/30 active:scale-95"
      >
        {loading ? (
          <>
            <Loader2 className="w-4 h-4 animate-spin" />
            Starting Scan…
          </>
        ) : (
          <>
            <Play className="w-4 h-4" />
            Run Scan
          </>
        )}
      </button>
      {error && (
        <p className="text-xs text-red-400">⚠ {error}</p>
      )}
    </div>
  );
}
