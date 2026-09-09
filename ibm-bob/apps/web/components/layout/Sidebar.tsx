'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  BarChart3,
  Code2,
  FolderGit2,
  GitBranch,
  Layers,
  Zap,
} from 'lucide-react';
import { cn } from '@/lib/utils';

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: BarChart3 },
  { name: 'Projects', href: '/projects', icon: FolderGit2 },
  { name: 'Phase Reports (1-18)', href: '/projects/proj_demo/phases', icon: Layers },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 w-60 flex flex-col bg-slate-900/95 border-r border-slate-800/80 backdrop-blur-md z-30 shadow-2xl">
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-slate-800/80">
        <div className="relative">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center shadow-lg shadow-brand-500/30">
            <Zap className="w-5 h-5 text-white" />
          </div>
          <div className="absolute -inset-0.5 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 opacity-30 blur-sm -z-10" />
        </div>
        <div>
          <div className="text-sm font-bold text-white tracking-tight">IBM BOB</div>
          <div className="text-[10px] text-brand-400 font-bold tracking-widest uppercase">
            Intelligence Engine
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navigation.map((item) => {
          let isActive = false;
          if (item.href === '/dashboard') {
            isActive = pathname === '/' || pathname === '/dashboard';
          } else if (item.href === '/projects') {
            // Match /projects or /projects/[id] but not /projects/proj_demo/phases
            isActive =
              (pathname === '/projects' || pathname.startsWith('/projects/')) &&
              !pathname.endsWith('/phases');
          } else if (item.href === '/projects/proj_demo/phases') {
            isActive = pathname.endsWith('/phases');
          } else {
            isActive = pathname === item.href || pathname.startsWith(item.href + '/');
          }

          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn('sidebar-link', isActive && 'active')}
            >
              <item.icon className={cn('w-4 h-4 flex-shrink-0', isActive ? 'text-brand-400' : 'text-slate-400')} />
              <span>{item.name}</span>
            </Link>
          );
        })}
      </nav>

      {/* Phase badge */}
      <div className="px-3.5 py-4 border-t border-slate-800/80">
        <div className="glass-card p-3.5 border-cyan-800/40 bg-cyan-950/20 relative overflow-hidden">
          <div className="flex items-center gap-2 mb-1">
            <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
            <span className="text-xs font-bold text-cyan-400">All 18 Engines Active</span>
          </div>
          <p className="text-[10px] text-slate-300 leading-relaxed">
            Full 18-Phase Architecture & QA Intelligence Engine Operational.
          </p>
        </div>
      </div>
    </aside>
  );
}

