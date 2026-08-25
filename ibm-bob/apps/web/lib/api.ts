/**
 * IBM BOB — Typed API client
 * All API calls go through this module. Never call fetch directly from components.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ─────────────────────────────────────────────────────────────────────────────
// Types
// ─────────────────────────────────────────────────────────────────────────────

export interface Project {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
  repository_count: number;
}

export interface ProjectListResponse {
  items: Project[];
  total: number;
}

export interface Repository {
  id: string;
  project_id: string;
  name: string;
  description: string | null;
  source_type: string;
  local_path: string | null;
  remote_url: string | null;
  default_branch: string | null;
  scan_count: number;
  created_at: string;
  updated_at: string;
}

export interface RepositoryListResponse {
  items: Repository[];
  total: number;
}

export interface Scan {
  id: string;
  repository_id: string;
  status: 'queued' | 'running' | 'completed' | 'failed' | 'cancelled';
  current_stage: string | null;
  progress: number;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface LanguageStatistic {
  language: string;
  file_count: number;
  line_count: number;
  percentage: number;
}

export interface FileClassificationSummary {
  source: number;
  test: number;
  configuration: number;
  documentation: number;
  asset: number;
  generated: number;
  dependency: number;
  unknown: number;
}

export interface ScanManifest {
  scan_id: string;
  repository_id: string;
  status: string;
  total_files: number;
  total_bytes: number;
  total_lines: number;
  source_files: number;
  test_files: number;
  configuration_files: number;
  documentation_files: number;
  ignored_files: number;
  binary_files: number;
  languages: LanguageStatistic[];
  classifications: FileClassificationSummary;
  scan_duration_seconds: number | null;
  started_at: string | null;
  completed_at: string | null;
}

// ─────────────────────────────────────────────────────────────────────────────
// HTTP helpers
// ─────────────────────────────────────────────────────────────────────────────

async function apiRequest<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    cache: 'no-store',
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ message: 'Unknown error' }));
    throw new Error(error.message || `HTTP ${response.status}`);
  }

  if (response.status === 204) return undefined as T;
  return response.json();
}

// ─────────────────────────────────────────────────────────────────────────────
// Projects
// ─────────────────────────────────────────────────────────────────────────────

export const projectsApi = {
  list: (limit = 50, offset = 0): Promise<ProjectListResponse> =>
    apiRequest(`/api/v1/projects?limit=${limit}&offset=${offset}`),

  get: (id: string): Promise<Project> =>
    apiRequest(`/api/v1/projects/${id}`),

  create: (data: { name: string; description?: string }): Promise<Project> =>
    apiRequest('/api/v1/projects', { method: 'POST', body: JSON.stringify(data) }),

  update: (id: string, data: { name?: string; description?: string }): Promise<Project> =>
    apiRequest(`/api/v1/projects/${id}`, { method: 'PUT', body: JSON.stringify(data) }),

  delete: (id: string): Promise<void> =>
    apiRequest(`/api/v1/projects/${id}`, { method: 'DELETE' }),
};

// ─────────────────────────────────────────────────────────────────────────────
// Repositories
// ─────────────────────────────────────────────────────────────────────────────

export const repositoriesApi = {
  listByProject: (projectId: string): Promise<RepositoryListResponse> =>
    apiRequest(`/api/v1/projects/${projectId}/repositories`),

  get: (id: string): Promise<Repository> =>
    apiRequest(`/api/v1/repositories/${id}`),

  create: (
    projectId: string,
    data: { name: string; description?: string; source_type: string; local_path?: string }
  ): Promise<Repository> =>
    apiRequest(`/api/v1/projects/${projectId}/repositories`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
};

export interface ScanListResponse {
  items: Scan[];
  total: number;
}

// ─────────────────────────────────────────────────────────────────────────────
// Scans
// ─────────────────────────────────────────────────────────────────────────────

export const scansApi = {
  create: (repositoryId: string): Promise<Scan> =>
    apiRequest(`/api/v1/repositories/${repositoryId}/scans`, { method: 'POST' }),

  listByRepository: (repositoryId: string, limit = 20, offset = 0): Promise<ScanListResponse> =>
    apiRequest(`/api/v1/repositories/${repositoryId}/scans?limit=${limit}&offset=${offset}`),

  list: (limit = 50, offset = 0): Promise<ScanListResponse> =>
    apiRequest(`/api/v1/scans?limit=${limit}&offset=${offset}`),

  get: (scanId: string): Promise<Scan> =>
    apiRequest(`/api/v1/scans/${scanId}`),

  getStatus: (scanId: string): Promise<Scan> =>
    apiRequest(`/api/v1/scans/${scanId}/status`),

  getManifest: (scanId: string): Promise<ScanManifest> =>
    apiRequest(`/api/v1/scans/${scanId}/manifest`),
};

// ─────────────────────────────────────────────────────────────────────────────
// Health
// ─────────────────────────────────────────────────────────────────────────────

export const healthApi = {
  check: (): Promise<{ status: string; version: string; environment: string }> =>
    apiRequest('/health'),
};
