'use client';

import React, { useState } from 'react';
import { ASTNode } from '@/lib/api';
import { ChevronRight, ChevronDown, Code, AlertTriangle, Hash } from 'lucide-react';

interface ASTTreeNodeProps {
  node: ASTNode;
  childrenMap: Map<string | null, ASTNode[]>;
  depth?: number;
}

function ASTTreeNode({ node, childrenMap, depth = 0 }: ASTTreeNodeProps) {
  const children = childrenMap.get(node.id) ?? [];
  const [isOpen, setIsOpen] = useState(depth < 2);

  const hasChildren = children.length > 0;

  return (
    <div className="text-xs font-mono select-none">
      <div
        className={`flex items-center gap-2 py-1 px-2 rounded hover:bg-slate-800/60 cursor-pointer transition-colors ${
          node.is_error ? 'bg-rose-950/30 text-rose-300' : 'text-slate-200'
        }`}
        style={{ paddingLeft: `${Math.max(depth * 16 + 8, 8)}px` }}
        onClick={() => hasChildren && setIsOpen(!isOpen)}
      >
        {hasChildren ? (
          isOpen ? (
            <ChevronDown className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
          ) : (
            <ChevronRight className="w-3.5 h-3.5 text-slate-400 flex-shrink-0" />
          )
        ) : (
          <span className="w-3.5 h-3.5 inline-block" />
        )}

        <span className={`font-bold ${node.named ? 'text-indigo-400' : 'text-slate-400'}`}>
          {node.node_type}
        </span>

        {node.field_name && (
          <span className="text-purple-300 bg-purple-950/60 px-1.5 py-0.5 rounded text-[10px] ring-1 ring-purple-800/40">
            field: {node.field_name}
          </span>
        )}

        {node.is_error && (
          <span className="flex items-center gap-1 text-rose-400 bg-rose-950/80 px-1.5 py-0.5 rounded text-[10px]">
            <AlertTriangle className="w-3 h-3" /> SYNTAX ERROR
          </span>
        )}

        <span className="ml-auto text-[10px] text-slate-500 font-mono">
          L{node.start_line + 1}:{node.start_column} - L{node.end_line + 1}:{node.end_column}
        </span>
      </div>

      {hasChildren && isOpen && (
        <div className="border-l border-slate-800/80 ml-4">
          {children.map((childNode) => (
            <ASTTreeNode
              key={childNode.id}
              node={childNode}
              childrenMap={childrenMap}
              depth={depth + 1}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export function ASTTreeView({ nodes }: { nodes: ASTNode[] }) {
  if (!nodes || nodes.length === 0) {
    return (
      <div className="p-6 text-slate-500 text-xs font-mono text-center">
        No AST nodes found for this file.
      </div>
    );
  }

  // Build parent-child map for tree rendering
  const childrenMap = new Map<string | null, ASTNode[]>();
  nodes.forEach((node) => {
    const parentId = node.parent_id ?? null;
    if (!childrenMap.has(parentId)) {
      childrenMap.set(parentId, []);
    }
    childrenMap.get(parentId)!.push(node);
  });

  const rootNodes = childrenMap.get(null) ?? (nodes.length > 0 ? [nodes[0]] : []);

  return (
    <div className="bg-slate-950 border border-slate-800 rounded-lg p-3 overflow-x-auto max-h-[500px] overflow-y-auto">
      <div className="text-xs text-slate-400 font-mono mb-3 flex items-center justify-between border-b border-slate-800 pb-2">
        <span className="flex items-center gap-2">
          <Code className="w-4 h-4 text-indigo-400" />
          Concrete Syntax Tree (CST/AST)
        </span>
        <span className="text-[11px] text-slate-500">{nodes.length} nodes</span>
      </div>
      {rootNodes.map((root) => (
        <ASTTreeNode key={root.id} node={root} childrenMap={childrenMap} />
      ))}
    </div>
  );
}
