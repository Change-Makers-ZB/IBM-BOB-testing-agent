import type { Metadata } from 'next';
import { projectsApi } from '@/lib/api';
import ProjectsClientView from './ProjectsClientView';

export const metadata: Metadata = {
  title: 'Projects — IBM BOB',
  description: 'Manage your software analysis projects.',
};
export const dynamic = 'force-dynamic';

export default async function ProjectsPage() {
  let projects = { items: [] as any[], total: 0 };
  let error: string | null = null;

  try {
    projects = await projectsApi.list(100, 0);
  } catch (e) {
    error = String(e);
  }

  return (
    <ProjectsClientView
      initialProjects={projects.items}
      total={projects.total}
      error={error}
    />
  );
}
