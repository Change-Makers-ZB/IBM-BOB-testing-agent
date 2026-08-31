'use client';

import React, { useState } from 'react';
import { KnowledgeGraphSummaryResponse, KnowledgeGraphNodeItem } from '@/lib/api';
import { KnowledgeGraphSummaryPanel } from './KnowledgeGraphSummaryPanel';
import { KnowledgeGraphExplorer } from './KnowledgeGraphExplorer';
import { NodeDetailModal } from './NodeDetailModal';
import { ImpactAnalysisView } from './ImpactAnalysisView';

interface Props {
  scanId: string;
  summary: KnowledgeGraphSummaryResponse;
}

export function KnowledgeGraphSection({ scanId, summary }: Props) {
  const [selectedNode, setSelectedNode] = useState<KnowledgeGraphNodeItem | null>(null);
  const [impactNode, setImpactNode] = useState<KnowledgeGraphNodeItem | null>(null);

  return (
    <div className="space-y-6 pt-6 border-t border-slate-800/80">
      <KnowledgeGraphSummaryPanel summary={summary} />
      <KnowledgeGraphExplorer
        scanId={scanId}
        onSelectNode={(node) => setSelectedNode(node)}
        onSelectImpactNode={(node) => setImpactNode(node)}
      />

      {/* Modals */}
      <NodeDetailModal node={selectedNode} onClose={() => setSelectedNode(null)} />
      <ImpactAnalysisView scanId={scanId} node={impactNode} onClose={() => setImpactNode(null)} />
    </div>
  );
}
