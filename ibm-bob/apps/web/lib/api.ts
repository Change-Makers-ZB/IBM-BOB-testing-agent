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
// AST / CST Code Intelligence Types
// ─────────────────────────────────────────────────────────────────────────────

export interface ASTSummary {
  scan_id: string;
  parsed_files: number;
  failed_files: number;
  unsupported_files: number;
  total_ast_nodes: number;
  total_functions: number;
  total_classes: number;
  total_imports: number;
  total_exports: number;
  total_syntax_errors: number;
  parse_duration_seconds: number | null;
}

export interface ParserStatusEntry {
  language: string;
  parser_level: number;
  parser_name: string;
  parser_version: string;
  status: string;
  file_count: number;
  parsed_count: number;
  failed_count: number;
  error_count: number;
}

export interface ParserStatusListResponse {
  items: ParserStatusEntry[];
}

export interface ASTNode {
  id: string;
  parser_run_id: string;
  file_id: string;
  language: string;
  node_type: string;
  named: boolean;
  field_name: string | null;
  parent_id: string | null;
  sibling_index: number;
  depth: number;
  start_byte: number;
  end_byte: number;
  start_line: number;
  start_column: number;
  end_line: number;
  end_column: number;
  text_hash: string | null;
  is_error: boolean;
  is_missing: boolean;
}

export interface FileASTResponse {
  file_id: string;
  parser_run_id: string;
  language: string;
  parser_name: string;
  parser_version: string;
  grammar_version: string;
  status: string;
  ast_node_count: number;
  error_node_count: number;
  parse_duration_ms: number;
  nodes: ASTNode[];
}

export interface ProgramEntity {
  id: string;
  file_id: string;
  parser_run_id: string;
  language: string;
  entity_type: string;
  name: string;
  qualified_name: string;
  start_line: number;
  start_column: number;
  end_line: number;
  end_column: number;
  parent_id: string | null;
  entity_metadata: Record<string, any> | null;
}

export interface EntityListResponse {
  items: ProgramEntity[];
  total: number;
  limit: number;
  offset: number;
}

export interface ASTDiagnostic {
  id: string;
  file_id: string;
  parser_run_id: string;
  severity: string;
  message: string;
  node_type: string | null;
  error_code: string | null;
  start_line: number;
  start_column: number;
  end_line: number;
  end_column: number;
  parser: string;
  parser_version: string;
}

export interface DiagnosticListResponse {
  items: ASTDiagnostic[];
}

export const astApi = {
  getSummary: (scanId: string): Promise<ASTSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/ast/summary`),

  getParserStatus: (scanId: string): Promise<ParserStatusListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/parser-status`),

  getFileAst: (fileId: string): Promise<FileASTResponse> =>
    apiRequest(`/api/v1/files/${fileId}/ast`),

  getFileEntities: (fileId: string, entityType?: string, limit = 100, offset = 0): Promise<EntityListResponse> =>
    apiRequest(`/api/v1/files/${fileId}/entities?${entityType ? `entity_type=${entityType}&` : ''}limit=${limit}&offset=${offset}`),

  getFileDiagnostics: (fileId: string): Promise<DiagnosticListResponse> =>
    apiRequest(`/api/v1/files/${fileId}/diagnostics`),

  getEntity: (entityId: string): Promise<ProgramEntity> =>
    apiRequest(`/api/v1/entities/${entityId}`),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 3 Symbol & Module Intelligence Types & API
// ─────────────────────────────────────────────────────────────────────────────

export interface SymbolItem {
  id: string;
  scan_id: string;
  file_id: string;
  scope_id: string | null;
  name: string;
  qualified_name: string;
  symbol_kind: string;
  language: string;
  declaration_node_id: string | null;
  parent_symbol_id: string | null;
  visibility: string;
  is_exported: boolean;
  is_imported: boolean;
  is_external: boolean;
  start_line: number;
  start_column: number;
  end_line: number;
  end_column: number;
}

export interface SymbolListResponse {
  symbols: SymbolItem[];
  total: number;
  limit: number;
  offset: number;
}

export interface ResolutionSummary {
  scan_id: string;
  total_symbols: number;
  total_references: number;
  resolved_references: number;
  unresolved_references: number;
  external_references: number;
  resolution_rate_percentage: number;
}

export interface ModuleItem {
  id: string;
  scan_id: string;
  file_id: string | null;
  module_name: string;
  qualified_name: string;
  language: string;
  package: string | null;
  namespace: string | null;
  path: string;
}

export interface DependencyItem {
  id: string;
  scan_id: string;
  source_module_id: string;
  target_module_id: string | null;
  dependency_type: string;
  imported_symbol: string | null;
  alias: string | null;
  confidence: number;
  resolution_status: string;
}

export const symbolsApi = {
  list: (scanId: string, limit = 50, offset = 0): Promise<SymbolListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/symbols?limit=${limit}&offset=${offset}`),

  search: (scanId: string, query: string, limit = 50, offset = 0): Promise<SymbolListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/symbols/search?q=${encodeURIComponent(query)}&limit=${limit}&offset=${offset}`),

  getResolutionSummary: (scanId: string): Promise<ResolutionSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/resolution-summary`),
};

export const modulesApi = {
  listModules: (scanId: string): Promise<ModuleItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/modules`),

  listDependencies: (scanId: string): Promise<DependencyItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/dependencies`),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 4 Call Graph Intelligence Types & API
// ─────────────────────────────────────────────────────────────────────────────

export interface CallSiteItem {
  id: string;
  scan_id: string;
  file_id: string;
  caller_symbol_id: string | null;
  callee_symbol_id: string | null;
  source_node_id: string | null;
  source_text: string;
  callee_name: string;
  start_line: number;
  start_column: number;
  end_line: number;
  end_column: number;
  call_kind: string;
  resolution_status: string;
  resolution_reason: string | null;
  dispatch_kind: string;
  confidence: number;
  call_metadata: Record<string, any>;
}

export interface CallSiteListResponse {
  call_sites: CallSiteItem[];
  total: number;
  limit: number;
  offset: number;
}

export interface CallEdgeItem {
  id: string;
  scan_id: string;
  caller_symbol_id: string;
  callee_symbol_id: string;
  call_site_id: string | null;
  edge_type: string;
  resolution_status: string;
  dispatch_kind: string;
  source_file_id: string;
  source_line: number;
  edge_metadata: Record<string, any>;
}

export interface CallEdgeListResponse {
  edges: CallEdgeItem[];
  total: number;
  limit: number;
  offset: number;
}

export interface CallGraphSummary {
  scan_id: string;
  total_call_sites: number;
  total_call_edges: number;
  resolved_calls: number;
  unresolved_calls: number;
  ambiguous_calls: number;
  dynamic_calls: number;
  external_calls: number;
  resolution_rate_percentage: number;
  max_fan_in: number;
  max_fan_out: number;
}

export const callGraphApi = {
  getSummary: (scanId: string): Promise<CallGraphSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/call-graph/summary`),

  listSites: (scanId: string, limit = 50, offset = 0): Promise<CallSiteListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/call-graph/sites?limit=${limit}&offset=${offset}`),

  listEdges: (scanId: string, limit = 50, offset = 0): Promise<CallEdgeListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/call-graph/edges?limit=${limit}&offset=${offset}`),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 5: Control Flow Intelligence API Types & Helpers
// ─────────────────────────────────────────────────────────────────────────────

export interface CFGSummary {
  scan_id: string;
  total_cfgs: number;
  total_basic_blocks: number;
  total_edges: number;
  total_branches: number;
  total_loops: number;
  average_cyclomatic_complexity: number;
  max_cyclomatic_complexity: number;
}

export interface CFGItem {
  id: string;
  scan_id: string;
  file_id: string;
  symbol_id: string | null;
  name: string;
  entry_block_id: string | null;
  exit_block_id: string | null;
  total_blocks: number;
  total_edges: number;
  total_branches: number;
  total_loops: number;
  cyclomatic_complexity: number;
  has_unreachable_blocks: boolean;
  metadata_json: Record<string, unknown>;
}

export interface CFGListResponse {
  items: CFGItem[];
  total: number;
}

export interface CFGBlockItem {
  id: string;
  cfg_id: string;
  scan_id: string;
  sequence_number: number;
  node_ids: string[];
  statement_count: number;
  start_line: number;
  start_column: number;
  end_line: number;
  end_column: number;
  block_type: string;
  is_entry: boolean;
  is_exit: boolean;
  metadata_json: Record<string, unknown>;
}

export interface CFGEdgeItem {
  id: string;
  cfg_id: string;
  scan_id: string;
  source_block_id: string;
  target_block_id: string;
  edge_type: string;
  condition: string | null;
  condition_node_id: string | null;
  label: string | null;
  source_line: number;
  target_line: number;
  metadata_json: Record<string, unknown>;
}

export const cfgApi = {
  getSummary: (scanId: string): Promise<CFGSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/cfg/summary`),

  listCFGs: (scanId: string, limit = 50, offset = 0): Promise<CFGListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/cfgs?limit=${limit}&offset=${offset}`),

  getCFG: (cfgId: string): Promise<CFGItem> =>
    apiRequest(`/api/v1/cfgs/${cfgId}`),

  getBlocks: (cfgId: string): Promise<CFGBlockItem[]> =>
    apiRequest(`/api/v1/cfgs/${cfgId}/blocks`),

  getEdges: (cfgId: string): Promise<CFGEdgeItem[]> =>
    apiRequest(`/api/v1/cfgs/${cfgId}/edges`),
};

/**
 * Get the correct MIME type for a given file extension/format.
 */
function _getMimeType(format: string): string {
  const mimeMap: Record<string, string> = {
    html: 'text/html',
    htm: 'text/html',
    pdf: 'application/pdf',
    json: 'application/json',
    csv: 'text/csv',
    md: 'text/markdown',
    txt: 'text/plain',
  };
  return mimeMap[format.toLowerCase()] || 'application/octet-stream';
}

/**
 * Download a file from a URL. Fetches the content, creates a properly-typed
 * Blob, and triggers a browser download with the correct MIME type so the
 * file can be opened after download.
 */
export async function downloadFile(url: string, filename: string): Promise<void> {
  const fullUrl = url.startsWith('http') ? url : `${API_BASE}${url.startsWith('/') ? '' : '/'}${url}`;
  const ext = filename.split('.').pop()?.toLowerCase() || 'html';
  const mimeType = _getMimeType(ext);

  try {
    const res = await fetch(fullUrl);
    if (!res.ok) {
      throw new Error(`Failed to fetch report file (${res.status} ${res.statusText})`);
    }
    // Read as text for text formats, arrayBuffer for binary (pdf)
    let blob: Blob;
    if (ext === 'pdf') {
      const buf = await res.arrayBuffer();
      blob = new Blob([buf], { type: mimeType });
    } else {
      const text = await res.text();
      blob = new Blob([text], { type: mimeType });
    }
    const blobUrl = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = blobUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(blobUrl), 3000);
  } catch (err) {
    console.error('Download error:', err);
    // Fallback: direct link
    const a = document.createElement('a');
    a.href = fullUrl;
    a.download = filename;
    a.target = '_blank';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  }
}

/**
 * Open a report in a new browser tab for immediate viewing.
 * Fetches the HTML version and renders it in a new tab.
 */
export async function openReportInNewTab(url: string): Promise<void> {
  const fullUrl = url.startsWith('http') ? url : `${API_BASE}${url.startsWith('/') ? '' : '/'}${url}`;
  // Force html format for viewability
  const viewUrl = fullUrl.includes('format=')
    ? fullUrl.replace(/format=[^&]+/, 'format=html')
    : fullUrl + (fullUrl.includes('?') ? '&' : '?') + 'format=html';
  try {
    const res = await fetch(viewUrl);
    if (!res.ok) throw new Error(`Failed to load report (${res.status})`);
    const html = await res.text();
    const blob = new Blob([html], { type: 'text/html' });
    const blobUrl = URL.createObjectURL(blob);
    window.open(blobUrl, '_blank');
    // Revoke after a delay to give the tab time to load
    setTimeout(() => URL.revokeObjectURL(blobUrl), 30000);
  } catch (err) {
    console.error('Open report error:', err);
    window.open(viewUrl, '_blank');
  }
}

export const reportsApi = {
  getPhaseReportUrl: (phaseNum: number, format: string = 'html'): string =>
    `${API_BASE}/api/v1/reports/phase${phaseNum}/download?format=${format}`,

  getPhaseReportText: (phaseNum: number): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase${phaseNum}`).then((r) => r.text()),

  getPhase1ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase1/download?format=${format}`,
  getPhase2ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase2/download?format=${format}`,
  getPhase3ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase3/download?format=${format}`,
  getPhase4ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase4/download?format=${format}`,
  getPhase5ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase5/download?format=${format}`,
  getPhase5ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase5`).then((r) => r.text()),
  getPhase6ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase6/download?format=${format}`,
  getPhase6ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase6`).then((r) => r.text()),
  getPhase7ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase7/download?format=${format}`,
  getPhase7ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase7`).then((r) => r.text()),
  getPhase8ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase8/download?format=${format}`,
  getPhase8ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase8`).then((r) => r.text()),
  getPhase9ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase9/download?format=${format}`,
  getPhase9ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase9`).then((r) => r.text()),
  getPhase10ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase10/download?format=${format}`,
  getPhase10ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase10`).then((r) => r.text()),
  getPhase11ReportUrl: (format = 'html'): string => `${API_BASE}/api/v1/reports/phase11/download?format=${format}`,
  getPhase11ReportText: (): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/phase11`).then((r) => r.text()),
  getScanMarkdownReportUrl: (scanId: string, format = 'html'): string =>
    `${API_BASE}/api/v1/reports/scans/${scanId}/download?format=${format}`,
  getScanReportText: (scanId: string): Promise<string> =>
    fetch(`${API_BASE}/api/v1/reports/scans/${scanId}/download`).then((r) => r.text()),
  downloadFile,
  openReportInNewTab,
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 6: Data Flow Intelligence API Types & Helpers
// ─────────────────────────────────────────────────────────────────────────────

export interface DataDefinition {
  id: string;
  scan_id: string;
  cfg_id: string;
  block_id: string;
  symbol_id: string;
  symbol_name: string;

  definition_type: string;
  source_line: number;
  source_column: number;
}

export interface DataUse {
  id: string;
  scan_id: string;
  cfg_id: string;
  block_id: string;
  symbol_id: string;
  symbol_name: string;
  use_type: string;
  source_line: number;
  source_column: number;
}

export interface DataFlowEdge {
  id: string;
  scan_id: string;
  source_entity_id: string;
  target_entity_id: string;
  edge_type: string;
  source_symbol_id?: string | null;
  target_symbol_id?: string | null;
  source_line: number;
  target_line: number;
  confidence: string;
  status: string;
}

export interface DataFlowSummary {
  scan_id: string;
  total_definitions: number;
  total_uses: number;
  total_def_use_edges: number;
  total_use_def_edges: number;
  reaching_definition_count: number;
  live_variable_count: number;
  dead_definition_count: number;
  dead_store_count: number;
  uninitialized_use_count: number;
  parameter_flow_count: number;
  return_flow_count: number;
  field_flow_count: number;
  closure_flow_count: number;
  data_flow_complexity_index: number;
}

export interface DataDefinitionListResponse {
  items: DataDefinition[];
  total: number;
}

export interface DataUseListResponse {
  items: DataUse[];
  total: number;
}

export interface DataFlowEdgeListResponse {
  items: DataFlowEdge[];
  total: number;
}

export const dataFlowApi = {
  getSummary: (scanId: string): Promise<DataFlowSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/summary`),

  listDefinitions: (scanId: string, limit = 50, offset = 0): Promise<DataDefinitionListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/definitions?limit=${limit}&offset=${offset}`),

  listUses: (scanId: string, limit = 50, offset = 0): Promise<DataUseListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/uses?limit=${limit}&offset=${offset}`),

  listEdges: (scanId: string, limit = 50, offset = 0): Promise<DataFlowEdgeListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/edges?limit=${limit}&offset=${offset}`),

  getUninitializedUses: (scanId: string, limit = 50, offset = 0): Promise<DataUseListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/uninitialized?limit=${limit}&offset=${offset}`),

  getDeadDefinitions: (scanId: string, limit = 50, offset = 0): Promise<DataDefinitionListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/dead-definitions?limit=${limit}&offset=${offset}`),

  getDeadStores: (scanId: string, limit = 50, offset = 0): Promise<DataDefinitionListResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/data-flow/dead-stores?limit=${limit}&offset=${offset}`),

  getSymbolDataFlow: (scanId: string, symbolId: string): Promise<{ definitions: DataDefinition[]; uses: DataUse[]; edges: DataFlowEdge[] }> =>
    apiRequest(`/api/v1/symbols/${encodeURIComponent(symbolId)}/data-flow?scan_id=${scanId}`),

  getCFGDataFlow: (scanId: string, cfgId: string): Promise<{ definitions: DataDefinition[]; uses: DataUse[]; edges: DataFlowEdge[] }> =>
    apiRequest(`/api/v1/cfgs/${cfgId}/data-flow?scan_id=${scanId}`),
};


// ─────────────────────────────────────────────────────────────────────────────
// Phase 7: Unified Code Knowledge Graph (UCKG) API Types & Helpers
// ─────────────────────────────────────────────────────────────────────────────

export interface KnowledgeGraphNodeItem {
  id: string;
  scan_id: string;
  project_id?: string | null;
  repository_id?: string | null;
  node_type: string;
  canonical_key: string;
  display_name: string;
  qualified_name: string;
  language?: string | null;
  file_id?: string | null;
  symbol_id?: string | null;
  start_line?: number | null;
  start_column?: number | null;
  end_line?: number | null;
  end_column?: number | null;
  phase_origin: string;
  semantic_status: string;
  node_metadata?: Record<string, any> | null;
}

export interface KnowledgeGraphEdgeItem {
  id: string;
  scan_id: string;
  source_node_id: string;
  target_node_id: string;
  edge_type: string;
  phase_origin: string;
  resolution_status: string;
  confidence: string;
  source_file_id?: string | null;
  source_line?: number | null;
  source_column?: number | null;
  target_file_id?: string | null;
  target_line?: number | null;
  target_column?: number | null;
  condition?: string | null;
  edge_metadata?: Record<string, any> | null;
}

export interface KnowledgeGraphSnapshotData {
  id: string;
  scan_id: string;
  schema_version: string;
  status: string;
  node_count: number;
  edge_count: number;
  provenance_completeness: number;
  resolution_rate: number;
  orphan_count: number;
  duplicate_count: number;
  analysis_versions?: Record<string, any> | null;
  created_at?: string;
}

export interface KnowledgeGraphSummaryResponse {
  scan_id: string;
  snapshot: KnowledgeGraphSnapshotData;
  metrics?: Record<string, any> | null;
}

export interface KnowledgeGraphNodeListResponse {
  items: KnowledgeGraphNodeItem[];
  total: number;
  limit: number;
  offset: number;
}

export interface KnowledgeGraphEdgeListResponse {
  items: KnowledgeGraphEdgeItem[];
  total: number;
  limit: number;
  offset: number;
}

export interface KnowledgeGraphIntegrityResponse {
  scan_id: string;
  node_count: number;
  edge_count: number;
  provenance_completeness: number;
  resolution_rate: number;
  orphan_count: number;
  duplicate_count: number;
  metrics?: Record<string, any> | null;
}

export interface ImpactAnalysisResponse {
  scan_id: string;
  target_node_id: string;
  target_node_name: string;
  target_node_type: string;
  target_file_path?: string | null;
  direct_callers_count: number;
  transitive_callers_count: number;
  dependent_files_count: number;
  dependent_modules_count: number;
  affected_tests_count: number;
  impact_level: string;
  direct_callers: Array<{ id: string; name: string; qualified_name: string; node_type: string; relationship: string; depth: number }>;
  transitive_callers: Array<{ id: string; name: string; qualified_name: string; node_type: string; relationship: string; depth: number }>;
  affected_files: string[];
  affected_modules: string[];
  affected_tests: Array<any>;
}

export const knowledgeGraphApi = {
  getSummary: (scanId: string): Promise<KnowledgeGraphSummaryResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/knowledge-graph/summary`),

  listNodes: (
    scanId: string,
    nodeType?: string,
    language?: string,
    limit = 50,
    offset = 0
  ): Promise<KnowledgeGraphNodeListResponse> => {
    let url = `/api/v1/scans/${scanId}/knowledge-graph/nodes?limit=${limit}&offset=${offset}`;
    if (nodeType) url += `&node_type=${encodeURIComponent(nodeType)}`;
    if (language) url += `&language=${encodeURIComponent(language)}`;
    return apiRequest(url);
  },

  listEdges: (
    scanId: string,
    edgeType?: string,
    phaseOrigin?: string,
    limit = 50,
    offset = 0
  ): Promise<KnowledgeGraphEdgeListResponse> => {
    let url = `/api/v1/scans/${scanId}/knowledge-graph/edges?limit=${limit}&offset=${offset}`;
    if (edgeType) url += `&edge_type=${encodeURIComponent(edgeType)}`;
    if (phaseOrigin) url += `&phase_origin=${encodeURIComponent(phaseOrigin)}`;
    return apiRequest(url);
  },

  getNode: (nodeId: string): Promise<KnowledgeGraphNodeItem> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}`),

  getNeighbors: (nodeId: string, maxDepth = 1, limit = 50): Promise<{ node: KnowledgeGraphNodeItem; neighbors: KnowledgeGraphNodeItem[]; edges: KnowledgeGraphEdgeItem[] }> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}/neighbors?max_depth=${maxDepth}&limit=${limit}`),

  getCallers: (nodeId: string): Promise<Array<{ caller: KnowledgeGraphNodeItem; edge: KnowledgeGraphEdgeItem }>> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}/callers`),

  getCallees: (nodeId: string): Promise<Array<{ callee: KnowledgeGraphNodeItem; edge: KnowledgeGraphEdgeItem }>> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}/callees`),

  getDependencies: (nodeId: string): Promise<Array<{ target: KnowledgeGraphNodeItem; edge: KnowledgeGraphEdgeItem }>> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}/dependencies`),

  getDependents: (nodeId: string): Promise<Array<{ source: KnowledgeGraphNodeItem; edge: KnowledgeGraphEdgeItem }>> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}/dependents`),

  getProvenance: (nodeId: string): Promise<Record<string, any>> =>
    apiRequest(`/api/v1/knowledge-graph/nodes/${encodeURIComponent(nodeId)}/provenance`),

  getImpact: (scanId: string, nodeId: string, maxDepth = 5): Promise<ImpactAnalysisResponse> =>
    apiRequest(`/api/v1/knowledge-graph/impact?scan_id=${scanId}&node_id=${encodeURIComponent(nodeId)}&max_depth=${maxDepth}`),

  getIntegrity: (scanId: string): Promise<KnowledgeGraphIntegrityResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/knowledge-graph/integrity`),
};

// ─────────────────────────────────────────────────────────────────────────────
// Health
// ─────────────────────────────────────────────────────────────────────────────

export const healthApi = {
  check: (): Promise<{ status: string; version: string; environment: string }> =>
    apiRequest('/health'),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 8: Logic Intelligence API Types & Client
// ─────────────────────────────────────────────────────────────────────────────

export interface LogicFindingItem {
  id: string;
  scan_id: string;
  project_id?: string | null;
  repository_id?: string | null;
  file_id?: string | null;
  symbol_id?: string | null;
  function_id?: string | null;
  cfg_id?: string | null;
  block_id?: string | null;
  rule_id: string;
  finding_type: string;
  category: string;
  severity: string;
  confidence: number;
  status: string;
  title: string;
  description: string;
  reason: string;
  source_location?: { line?: number; column?: number; file_path?: string } | null;
  fingerprint: string;
  evidence?: Array<{ evidence_type: string; description: string; snippet?: string }>;
  conditions?: string[];
  path?: any[];
  phase_origins?: string[];
  metadata_json?: Record<string, any> | null;
  created_at: string;
}

export interface LogicSummaryResponse {
  scan_id: string;
  total_findings: number;
  critical_findings: number;
  high_findings: number;
  medium_findings: number;
  low_findings: number;
  info_findings: number;
  confirmed_findings: number;
  probable_findings: number;
  possible_findings: number;
  heuristic_findings: number;
  metrics_data?: Record<string, any> | null;
}

export interface LogicFindingListResponse {
  items: LogicFindingItem[];
  total: number;
  limit: number;
  offset: number;
}

export const logicApi = {
  getSummary: (scanId: string): Promise<LogicSummaryResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/logic/summary`),

  getFindings: (
    scanId: string,
    params?: { severity?: string; confidence?: number; category?: string; finding_type?: string; status?: string; limit?: number; offset?: number }
  ): Promise<LogicFindingListResponse> => {
    let url = `/api/v1/scans/${scanId}/logic/findings?limit=${params?.limit || 50}&offset=${params?.offset || 0}`;
    if (params?.severity) url += `&severity=${params.severity}`;
    if (params?.confidence !== undefined) url += `&confidence=${params.confidence}`;
    if (params?.category) url += `&category=${params.category}`;
    if (params?.finding_type) url += `&finding_type=${params.finding_type}`;
    if (params?.status) url += `&status=${params.status}`;
    return apiRequest(url);
  },

  getFinding: (scanId: string, findingId: string): Promise<LogicFindingItem> =>
    apiRequest(`/api/v1/scans/${scanId}/logic/findings/${encodeURIComponent(findingId)}`),

  getWhy: (findingId: string): Promise<{ finding_id: string; title: string; explanation_chain: Array<{ step: number; phase: string; description: string }>; reason: string; evidence?: any[] }> =>
    apiRequest(`/api/v1/logic/findings/${encodeURIComponent(findingId)}/why`),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 9: AI Code Reasoning Engine (ACRE) API & Types
// ─────────────────────────────────────────────────────────────────────────────

export interface ReasoningClaim {
  statement: string;
  claim_type: string;
  certainty: string;
  validation_status: string;
  evidence_ids?: string[];
  reason?: string;
}

export interface ReasoningEvidenceSummary {
  provenance_fingerprint: string;
  symbols_count: number;
  nodes_count: number;
  edges_count: number;
  findings_count: number;
  snippets_count: number;
}

export interface ReasoningTraceData {
  source: string;
  sink: string;
  intermediate_nodes?: any[];
  intermediate_edges?: any[];
  conditions?: string[];
  confidence: number;
}

export interface AIReasoningResponse {
  response_id: string;
  scan_id: string;
  session_id?: string;
  query: string;
  mode?: string;
  answer: string;
  certainty: string;
  confidence: number;
  claims: ReasoningClaim[];
  evidence: ReasoningEvidenceSummary;
  citations: Array<{ type: string; file_path?: string; start_line?: number; end_line?: number; name?: string; rule_id?: string; title?: string }>;
  trace?: ReasoningTraceData | null;
  audit?: {
    latency_ms: number;
    input_tokens: number;
    output_tokens: number;
    cost_usd: number;
    valid_claims: number;
    rejected_claims: number;
  };
  ambiguities?: string[];
  limitations?: string[];
  model: string;
  prompt_version: string;
}

export const aiApi = {
  reason: (scanId: string, query: string, scope = 'repository', mode?: string): Promise<AIReasoningResponse> =>
    apiRequest('/api/v1/ai/reason', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, query, scope, mode }),
    }),
  explain: (scanId: string, query: string, scope = 'repository'): Promise<AIReasoningResponse> =>
    apiRequest('/api/v1/ai/explain', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, query, scope }),
    }),
  trace: (scanId: string, query: string): Promise<AIReasoningResponse> =>
    apiRequest('/api/v1/ai/trace', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, query }),
    }),
  impact: (scanId: string, query: string): Promise<AIReasoningResponse> =>
    apiRequest('/api/v1/ai/impact', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, query }),
    }),
  investigate: (scanId: string, query: string): Promise<AIReasoningResponse> =>
    apiRequest('/api/v1/ai/investigate', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, query }),
    }),
  architecture: (scanId: string, query: string): Promise<AIReasoningResponse> =>
    apiRequest('/api/v1/ai/architecture', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, query }),
    }),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 10: QA Intelligence Engine (QAI) API & Types
// ─────────────────────────────────────────────────────────────────────────────

export interface QASummaryResponse {
  scan_id: string;
  total_requirements: number;
  tested_requirements: number;
  untested_requirements: number;
  total_tests: number;
  total_gaps: number;
  total_high_risk_areas: number;
  total_findings: number;
  total_regression_candidates: number;
  requirement_coverage_pct: number;
  branch_coverage_estimate_pct: number;
  logic_coverage_pct: number;
  coverage_type: string;
}

export interface QARiskItem {
  id: string;
  entity_name: string;
  entity_type: string;
  risk_score: number;
  risk_level: string;
  explanation: string;
  factors?: Record<string, any>;
}

export interface TestGapItem {
  id: string;
  gap_type: string;
  severity: string;
  confidence: number;
  title: string;
  description: string;
  code_entities: string[];
  evidence?: Record<string, any>;
  recommended_scenario: string;
}

export interface RequirementItem {
  id: string;
  title: string;
  description: string;
  source: string;
  source_type: string;
  requirement_type: string;
  priority: string;
  category: string;
  acceptance_criteria: string[];
  status: string;
}

export interface TestCaseItem {
  id: string;
  title: string;
  description: string;
  objective: string;
  test_type: string;
  priority: string;
  risk_level: string;
  source: string;
  status: string;
  file_path?: string;
  steps: Array<{ sequence: number; action: string; expected_result: string }>;
}

export interface RegressionImpactItem {
  id: string;
  changed_entity: string;
  affected_entities: string[];
  affected_tests: string[];
  affected_requirements: string[];
  priority: string;
  risk_level: string;
  reason: string;
}

export interface GeneratedScenarioResponse {
  id: string;
  scan_id: string;
  title: string;
  description: string;
  objective: string;
  trigger: string;
  inputs: Record<string, any>;
  expected_behavior: string;
  boundary_conditions: any[];
  related_requirements: string[];
  related_code: string[];
  risk_level: string;
  confidence: number;
  status: string;
}

export const qaApi = {
  getSummary: (scanId: string): Promise<QASummaryResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/summary`),

  getRisks: (scanId: string): Promise<QARiskItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/risks`),

  getTestGaps: (scanId: string): Promise<TestGapItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/test-gaps`),

  getRequirements: (scanId: string): Promise<RequirementItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/requirements`),

  getTests: (scanId: string): Promise<TestCaseItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/tests`),

  getScenarios: (scanId: string): Promise<GeneratedScenarioResponse[]> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/scenarios`),

  getRegression: (scanId: string): Promise<RegressionImpactItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/qa/regression`),

  generateScenario: (
    scanId: string,
    targetName: string,
    requirementTitle?: string,
    testType = 'UNIT'
  ): Promise<GeneratedScenarioResponse> =>
    apiRequest('/api/v1/qa/scenarios/generate', {
      method: 'POST',
      body: JSON.stringify({
        scan_id: scanId,
        target_name: targetName,
        requirement_title: requirementTitle,
        test_type: testType,
      }),
    }),
};

// ─────────────────────────────────────────────────────────────────────────────
// Phase 11: Intelligent Test Engine (ITE) API & Types
// ─────────────────────────────────────────────────────────────────────────────

export interface TestEngineSummaryResponse {
  scan_id: string;
  total_artifacts: number;
  review_required: number;
  approved: number;
  rejected: number;
  total_smells: number;
  quality_score: number;
}

export interface TestArtifactItem {
  id: string;
  type: string;
  language: string;
  framework: string;
  file_path?: string;
  target_symbol?: string;
  status: string;
  generation_method: string;
  confidence: number;
  risk: string;
  created_at?: string;
}

export interface TestArtifactDetail {
  id: string;
  scan_id: string;
  type: string;
  language: string;
  framework: string;
  file_path?: string;
  target_symbol?: string;
  content: string;
  status: string;
  generation_method: string;
  confidence: number;
  risk: string;
  validation: {
    syntax_valid: boolean;
    symbols_resolved: boolean;
    framework_valid: boolean;
    security_clean: boolean;
    issues: string[];
  };
}

export interface TestSmellItem {
  id: string;
  artifact_id: string;
  smell_type: string;
  severity: string;
  description: string;
  recommendation: string;
}

export const testEngineApi = {
  getSummary: (scanId: string): Promise<TestEngineSummaryResponse> =>
    apiRequest(`/api/v1/scans/${scanId}/tests/summary`),

  getArtifacts: (scanId: string): Promise<TestArtifactItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/tests/generated`),

  getArtifactDetail: (artifactId: string): Promise<TestArtifactDetail> =>
    apiRequest(`/api/v1/tests/generated/${artifactId}`),

  getSmells: (scanId: string): Promise<TestSmellItem[]> =>
    apiRequest(`/api/v1/scans/${scanId}/tests/smells`),

  generateTest: (
    mode: string,
    scanId: string,
    targetName: string,
    testType = 'UNIT_TEST',
    framework = 'pytest',
    language = 'python'
  ): Promise<any> =>
    apiRequest(`/api/v1/tests/generate/${mode}`, {
      method: 'POST',
      body: JSON.stringify({
        scan_id: scanId,
        target_name: targetName,
        test_type: testType,
        framework,
        language,
      }),
    }),

  reviewArtifact: (artifactId: string, action: string, comments?: string): Promise<any> =>
    apiRequest(`/api/v1/tests/generated/${artifactId}/review`, {
      method: 'POST',
      body: JSON.stringify({ action, comments }),
    }),
};

// Phase 12: Secure Test Execution & Runtime Validation Engine (STERE) Interfaces
export interface STEREExecutionSummary {
  scan_id: string;
  total_runs: number;
  passed: number;
  failed: number;
  flaky: number;
  failures_analyzed: number;
  overall_coverage_pct: number;
  security_status: string;
}

export interface STEREExecutionResult {
  execution_id: string;
  scan_id: string;
  status: string;
  exit_code: number;
  duration_ms: number;
  test_result: {
    test_name: string;
    status: string;
    duration_ms: number;
  };
  coverage_percentage: number;
  security_clean: boolean;
  failure_classification?: string;
  latency_ms: number;
}

export const executionApi = {
  getSummary: (scanId: string): Promise<STEREExecutionSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/execution/summary`),

  runTest: (
    scanId: string,
    targetPath = 'tests/unit/test_astparsesstage.py',
    executionMode = 'SINGLE_TEST',
    framework = 'pytest',
    coverageEnabled = true
  ): Promise<STEREExecutionResult> =>
    apiRequest('/api/v1/execution/run', {
      method: 'POST',
      body: JSON.stringify({
        scan_id: scanId,
        target_path: targetPath,
        execution_mode: executionMode,
        framework,
        coverage_enabled: coverageEnabled,
      }),
    }),

  getExecutionDetail: (executionId: string): Promise<any> =>
    apiRequest(`/api/v1/execution/${executionId}`),

  analyzeFailure: (executionId: string): Promise<any> =>
    apiRequest(`/api/v1/execution/${executionId}/analyze-failure`, {
      method: 'POST',
    }),
};

// Phase 13: Defect Intelligence Engine (DIE) Interfaces
export interface DIEDefectSummary {
  scan_id: string;
  total_defects: number;
  critical_count: number;
  high_count: number;
  regression_count: number;
  cluster_count: number;
  unresolved_count: number;
  confidence_score: string;
}

export interface DIEDefect {
  id: string;
  title: string;
  classification: string;
  severity: string;
  priority: string;
  status: string;
  confidence: string;
  root_cause: string;
  affected_symbol: string;
  affected_file: string;
  created_at: string;
}

export const defectsApi = {
  getSummary: (scanId: string): Promise<DIEDefectSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/defects/summary`),

  listDefects: (scanId: string): Promise<DIEDefect[]> =>
    apiRequest(`/api/v1/scans/${scanId}/defects`),

  getDefectDetail: (defectId: string): Promise<any> =>
    apiRequest(`/api/v1/defects/${defectId}`),

  reviewDefect: (defectId: string, action: string, comments?: string): Promise<any> =>
    apiRequest(`/api/v1/defects/${defectId}/review`, {
      method: 'POST',
      body: JSON.stringify({ action, comments }),
    }),

  queryAssistant: (scanId: string, defectId: string, query: string): Promise<any> =>
    apiRequest('/api/v1/defects/assistant', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, defect_id: defectId, query }),
    }),
};

// Phase 14: Intelligent Code Repair Engine (ICRE) Interfaces
export interface ICRERepairSummary {
  scan_id: string;
  total_repairs: number;
  candidates_count: number;
  validations_passed: number;
  review_required_count: number;
  approved_count: number;
  rejected_count: number;
  low_risk_score: number;
}

export interface ICRERepair {
  id: string;
  title: string;
  description: string;
  status: string;
  repair_type: string;
  confidence: string;
  risk_level: string;
  risk_score: number;
  files_changed: number;
  lines_added: number;
  lines_removed: number;
  created_at: string;
}

export const repairsApi = {
  getSummary: (scanId: string): Promise<ICRERepairSummary> =>
    apiRequest(`/api/v1/scans/${scanId}/repairs/summary`),

  listRepairs: (scanId: string): Promise<ICRERepair[]> =>
    apiRequest(`/api/v1/scans/${scanId}/repairs`),

  getRepairDetail: (repairId: string): Promise<any> =>
    apiRequest(`/api/v1/repairs/${repairId}`),

  reviewRepair: (repairId: string, action: string, comments?: string): Promise<any> =>
    apiRequest(`/api/v1/repairs/${repairId}/review`, {
      method: 'POST',
      body: JSON.stringify({ action, comments }),
    }),

  queryAssistant: (scanId: string, repairId: string, query: string): Promise<any> =>
    apiRequest('/api/v1/repairs/assistant', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, repair_id: repairId, query }),
    }),
};

// Phase 15: Continuous Quality Intelligence (CQI / CQO) Interfaces
export interface CQIQualitySummary {
  scan_id: string;
  total_pipelines: number;
  change_risk_level: string;
  change_risk_score: number;
  selected_strategy: string;
  selected_tests_count: number;
  gate_decision: string;
  release_status: string;
  active_regressions_count: number;
  coverage_pct: number;
}

export const qualityApi = {
  getSummary: (scanId: string): Promise<CQIQualitySummary> =>
    apiRequest(`/api/v1/scans/${scanId}/quality/summary`),

  getPipelineDetail: (pipelineId: string): Promise<any> =>
    apiRequest(`/api/v1/quality/pipeline/${pipelineId}`),

  overrideGate: (gateResultId: string, reason: string, action = 'OVERRIDE_APPROVE'): Promise<any> =>
    apiRequest(`/api/v1/quality/gates/${gateResultId}/override`, {
      method: 'POST',
      body: JSON.stringify({ reason, action }),
    }),

  queryAssistant: (scanId: string, pipelineId: string, query: string): Promise<any> =>
    apiRequest('/api/v1/quality/assistant', {
      method: 'POST',
      body: JSON.stringify({ scan_id: scanId, pipeline_id: pipelineId, query }),
    }),
};

// Phase 16: Release Intelligence (CQI / Release Decision) Interfaces
export interface ReleaseSummary {
  id: string;
  version: string;
  environment: string;
  release_type: string;
  status: string;
  risk_level: string;
  readiness_status: string;
  go_no_go: string;
  risk_score: number;
  blocking_conditions: string[];
  warnings: string[];
  recommendations: string[];
}

export const releaseApi = {
  getDetail: (releaseId: string): Promise<ReleaseSummary> =>
    apiRequest(`/api/v1/releases/${releaseId}`),

  analyze: (releaseId: string, data?: any): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/analyze`, {
      method: 'POST',
      body: JSON.stringify(data || {}),
    }),

  getReadiness: (releaseId: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/readiness`),

  getRisk: (releaseId: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/risk`),

  getChecklist: (releaseId: string): Promise<any[]> =>
    apiRequest(`/api/v1/releases/${releaseId}/checklist`),

  getDatabase: (releaseId: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/database`),

  getRollback: (releaseId: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/rollback`),

  approve: (releaseId: string, reviewer: string, role: string, reason: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/approve`, {
      method: 'POST',
      body: JSON.stringify({ reviewer, role, reason }),
    }),

  authorizeDeployment: (releaseId: string, authorized_by: string, reason: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/authorize-deployment`, {
      method: 'POST',
      body: JSON.stringify({ authorized_by, reason }),
    }),

  deploy: (releaseId: string, environment: string, strategy: string): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/deploy`, {
      method: 'POST',
      body: JSON.stringify({ environment, strategy }),
    }),

  validatePostDeployment: (releaseId: string, healthPass: boolean, latency: number, errorRate: number): Promise<any> =>
    apiRequest(`/api/v1/releases/${releaseId}/validate-post-deployment`, {
      method: 'POST',
      body: JSON.stringify({ health_check_pass: healthPass, latency_p95_ms: latency, error_rate_pct: errorRate }),
    }),

  queryAssistant: (releaseId: string, query: string): Promise<any> =>
    apiRequest('/api/v1/releases/assistant', {
      method: 'POST',
      body: JSON.stringify({ release_id: releaseId, query }),
    }),
};

// Phase 17: Production Observability & Runtime Intelligence Interfaces
export interface RuntimeProjectHealth {
  project_id: string;
  environment: string;
  health_status: string;
  total_services: number;
  active_anomalies: number;
  active_incidents: number;
  overall_availability_pct: number;
}

export const runtimeApi = {
  getProjectHealth: (projectId: string, environment = 'production'): Promise<RuntimeProjectHealth> =>
    apiRequest(`/api/v1/runtime/projects/${projectId}/health?environment=${environment}`),

  getServices: (projectId: string, environment = 'production'): Promise<any> =>
    apiRequest(`/api/v1/runtime/services?project_id=${projectId}&environment=${environment}`),

  getServiceGraph: (serviceName: string, projectId: string): Promise<any> =>
    apiRequest(`/api/v1/runtime/services/${serviceName}/graph?project_id=${projectId}`),

  detectAnomalies: (data: any): Promise<any> =>
    apiRequest('/api/v1/runtime/anomalies/detect', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  getAnomalies: (projectId: string): Promise<any> =>
    apiRequest(`/api/v1/runtime/anomalies?project_id=${projectId}`),

  getIncidents: (projectId: string): Promise<any> =>
    apiRequest(`/api/v1/runtime/incidents?project_id=${projectId}`),

  getIncidentDetail: (incidentId: string): Promise<any> =>
    apiRequest(`/api/v1/runtime/incidents/${incidentId}`),

  queryAssistant: (incidentId: string, query: string): Promise<any> =>
    apiRequest('/api/v1/runtime/incidents/assistant', {
      method: 'POST',
      body: JSON.stringify({ incident_id: incidentId, query }),
    }),
};

export interface PredictiveRiskProfile {
  project_id: string;
  overall_risk_score: number;
  overall_risk_level: string;
  defect_risk: number;
  regression_risk: number;
  test_risk: number;
  release_risk: number;
  deployment_risk: number;
  incident_risk: number;
  performance_risk: number;
  security_risk: number;
}

export const predictiveApi = {
  analyzeRisk: (data: any): Promise<any> =>
    apiRequest('/api/v1/predictions/analyze', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  getProjectRisk: (projectId: string): Promise<any> =>
    apiRequest(`/api/v1/predictions/projects/${projectId}/risk`),

  listModels: (): Promise<any> =>
    apiRequest('/api/v1/predictions/models'),

  queryAssistant: (projectId: string, query: string): Promise<any> =>
    apiRequest('/api/v1/predictions/assistant', {
      method: 'POST',
      body: JSON.stringify({ project_id: projectId, query }),
    }),
};

// ─────────────────────────────────────────────────────────────────────────────
// Universal Phase Completion Reporting API Types & Client Helpers
// ─────────────────────────────────────────────────────────────────────────────

export interface PhaseSummaryItem {
  phase_number: number;
  phase_id: string;
  name: string;
  short_name: string;
  category: string;
  status: string;
  completion_score: number;
  capabilities_count: number;
  last_verified: string;
}

export interface PhaseListResponse {
  project_id: string;
  total_phases: number;
  phases: PhaseSummaryItem[];
}

export const phaseReportsApi = {
  listPhases: (projectId: string): Promise<PhaseListResponse> =>
    apiRequest(`/api/v1/projects/${projectId}/phases`),

  getPhaseStatus: (projectId: string, phaseId: string): Promise<any> =>
    apiRequest(`/api/v1/projects/${projectId}/phases/${phaseId}`),

  getReportJson: (projectId: string, phaseId: string, scanId?: string): Promise<any> =>
    apiRequest(`/api/v1/projects/${projectId}/phases/${phaseId}/report${scanId ? `?scan_id=${scanId}` : ''}`),

  getDownloadUrl: (projectId: string, phaseId: string, format: string = 'pdf', scanId?: string): string =>
    `${API_BASE}/api/v1/projects/${projectId}/phases/${phaseId}/report/download?format=${format}${scanId ? `&scan_id=${scanId}` : ''}`,

  getHistory: (projectId: string, phaseId: string): Promise<any> =>
    apiRequest(`/api/v1/projects/${projectId}/phases/${phaseId}/reports/history`),

  getHistoricalReport: (projectId: string, phaseId: string, reportId: string): Promise<any> =>
    apiRequest(`/api/v1/projects/${projectId}/phases/${phaseId}/reports/${reportId}`),

  regenerateReport: (projectId: string, phaseId: string, scanId?: string): Promise<any> =>
    apiRequest(`/api/v1/projects/${projectId}/phases/${phaseId}/report/regenerate${scanId ? `?scan_id=${scanId}` : ''}`, { method: 'POST' }),
};



