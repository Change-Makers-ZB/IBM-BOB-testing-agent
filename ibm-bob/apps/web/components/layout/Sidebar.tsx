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
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 w-60 flex flex-col bg-gray-900/95 border-r border-gray-800/60 backdrop-blur-sm z-30">
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-gray-800/60">
        <div className="relative">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center shadow-lg shadow-brand-500/25">
            <Zap className="w-5 h-5 text-white" />
          </div>
          <div className="absolute -inset-0.5 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 opacity-20 blur-sm -z-10" />
        </div>
        <div>
          <div className="text-sm font-bold text-white tracking-tight">IBM BOB</div>
          <div className="text-[10px] text-gray-500 font-medium tracking-widest uppercase">
            Intelligence Engine
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
        {navigation.map((item) => {
          const isActive =
            pathname === item.href || pathname.startsWith(item.href + '/');
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn('sidebar-link', isActive && 'active')}
            >
              <item.icon className="w-4 h-4 flex-shrink-0" />
              {item.name}
            </Link>
          );
        })}
      </nav>

      {/* Phase badge */}
      <div className="px-4 py-4 border-t border-gray-800/60">
        <div className="glass-card p-3">
          <div className="flex items-center gap-2 mb-1">
            <Layers className="w-3.5 h-3.5 text-brand-400" />
            <span className="text-xs font-semibold text-brand-400">Phase 1</span>
          </div>
          <p className="text-[10px] text-gray-500 leading-relaxed">
            Repository Ingestion Pipeline active. AST parsing coming in Phase 2.
          </p>
        </div>
      </div>
    </aside>
  );
}
