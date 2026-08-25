'use client';

import { useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { scansApi } from '@/lib/api';

/**
 * Silently polls the scan status every N seconds while active.
 * Refreshes Next.js server components dynamically when status or progress changes.
 */
export default function ScanPoller({
  scanId,
  status,
  intervalMs = 2000,
}: {
  scanId: string;
  status: string;
  intervalMs?: number;
}) {
  const router = useRouter();
  const isActive = status === 'queued' || status === 'running';
  const lastStatusRef = useRef(status);

  useEffect(() => {
    if (!isActive) return;

    const id = setInterval(async () => {
      try {
        const latest = await scansApi.getStatus(scanId);
        if (latest.status !== lastStatusRef.current || latest.status === 'completed' || latest.status === 'failed') {
          lastStatusRef.current = latest.status;
          router.refresh();
        } else {
          router.refresh();
        }
      } catch {
        router.refresh();
      }
    }, intervalMs);

    return () => clearInterval(id);
  }, [scanId, isActive, intervalMs, router]);

  return null;
}
