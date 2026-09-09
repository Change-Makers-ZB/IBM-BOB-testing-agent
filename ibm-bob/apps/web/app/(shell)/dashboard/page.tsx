import type { Metadata } from 'next';
import { projectsApi, scansApi } from '@/lib/api';
import DashboardClientView from './DashboardClientView';

export const metadata: Metadata = {
  title: 'Dashboard — IBM BOB Software Intelligence',
  description: 'Overview of software projects, 18-phase architecture pipeline, repositories, and real-time code analytics.',
};

export const dynamic = 'force-dynamic';

async function getDashboardData() {
  try {
    const [projectsRes, scansRes] = await Promise.all([
      projectsApi.list(50, 0).catch(() => ({ items: [], total: 0 })),
      scansApi.list(10, 0).catch(() => ({ items: [], total: 0 })),
    ]);

    let latestManifest: any = null;
    const completedScan = scansRes?.items?.find((s) => s?.status === 'completed');
    if (completedScan) {
      try {
        latestManifest = await scansApi.getManifest(completedScan.id);
      } catch {
        // Optional fallback
      }
    }

    return {
      projects: projectsRes.items || [],
      totalProjects: projectsRes.total || 0,
      scans: scansRes.items || [],
      totalScans: scansRes.total || 0,
      latestManifest,
      error: null,
    };
  } catch (error) {
    return {
      projects: [],
      totalProjects: 0,
      scans: [],
      totalScans: 0,
      latestManifest: null,
      error: String(error),
    };
  }
}

export default async function DashboardPage() {
  const data = await getDashboardData();

  return (
    <DashboardClientView
      projects={data.projects}
      totalProjects={data.totalProjects}
      scans={data.scans}
      totalScans={data.totalScans}
      latestManifest={data.latestManifest}
      error={data.error}
    />
  );
}
