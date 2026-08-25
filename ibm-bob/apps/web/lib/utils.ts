/**
 * Utility helpers for the IBM BOB frontend.
 */

import { type ClassValue, clsx } from 'clsx';

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs);
}

export function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
}

export function formatNumber(n: number): string {
  return new Intl.NumberFormat().format(n);
}

export function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return '—';
  // Use a fixed locale ('en-GB') to produce deterministic output on both server
  // and client, preventing the React hydration mismatch error caused by
  // locale differences between Node.js (server) and the browser (client).
  return new Date(dateStr).toLocaleString('en-GB', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function formatDuration(seconds: number | null | undefined): string {
  if (seconds === null || seconds === undefined) return '—';
  if (seconds < 60) return `${seconds.toFixed(1)}s`;
  const mins = Math.floor(seconds / 60);
  const secs = Math.round(seconds % 60);
  return `${mins}m ${secs}s`;
}

export function statusColor(status: string): string {
  const map: Record<string, string> = {
    queued: 'text-yellow-400 bg-yellow-400/10 ring-yellow-400/30',
    running: 'text-blue-400 bg-blue-400/10 ring-blue-400/30',
    completed: 'text-emerald-400 bg-emerald-400/10 ring-emerald-400/30',
    failed: 'text-red-400 bg-red-400/10 ring-red-400/30',
    cancelled: 'text-gray-400 bg-gray-400/10 ring-gray-400/30',
  };
  return map[status.toLowerCase()] ?? 'text-gray-400 bg-gray-400/10 ring-gray-400/30';
}

export function languageColor(language: string): string {
  const colors: Record<string, string> = {
    Python: '#3572A5',       // Royal Blue
    JavaScript: '#F7DF1E',   // Bright Yellow
    TypeScript: '#3178C6',   // TS Blue
    JSON: '#F97316',         // Bright Vibrant Orange (highly visible on dark UI)
    Markdown: '#06B6D4',     // Vibrant Cyan
    YAML: '#E11D48',         // Rose / Crimson Red
    CSS: '#A855F7',          // Purple
    HTML: '#E34F26',         // Orange-Red
    SQL: '#EC4899',          // Pink
    Java: '#ED8B00',         // Amber
    'C#': '#179653',         // Emerald Green
    Go: '#00ADD8',           // Teal/Cyan
    'C++': '#F34B7D',        // Bright Pink
    Dart: '#0175C2',         // Blue
    Rust: '#DEA584',         // Rust Coral
    Shell: '#89E051',        // Bright Green
    Bash: '#89E051',         // Bright Green
    Vue: '#41B883',          // Vue Green
    Docker: '#0DB7ED',       // Docker Cyan
  };
  return colors[language] ?? '#6366f1';
}

