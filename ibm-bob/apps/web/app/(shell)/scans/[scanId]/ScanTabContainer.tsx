'use client';

import React, { useState } from 'react';
import {
  Layers,
  Code2,
  GitFork,
  Workflow,
  Network,
  BrainCircuit,
  Sparkles,
  ShieldCheck,
  Zap,
  Bug,
  Wrench,
  RotateCw,
  Rocket,
  Activity,
  TrendingUp,
  LayoutGrid,
  Search,
} from 'lucide-react';
import { ASTSummaryPanel } from '@/components/ast/ASTSummaryPanel';
import { ParserStatusTable } from '@/components/ast/ParserStatusTable';
import { FileExplorer } from '@/components/ast/FileExplorer';
import { ResolutionSummaryPanel } from '@/components/symbols/ResolutionSummaryPanel';
import { SymbolExplorer } from '@/components/symbols/SymbolExplorer';
import { ModuleDependencyView } from '@/components/symbols/ModuleDependencyView';
import { CallGraphSummaryPanel } from '@/components/callgraph/CallGraphSummaryPanel';
import { CallGraphExplorer } from '@/components/callgraph/CallGraphExplorer';
import { CFGSummaryPanel } from '@/components/cfg/CFGSummaryPanel';
import { CFGExplorer } from '@/components/cfg/CFGExplorer';
import { DataFlowSummaryPanel } from '@/components/dataflow/DataFlowSummaryPanel';
import { DataFlowExplorer } from '@/components/dataflow/DataFlowExplorer';
import { KnowledgeGraphSection } from '@/components/knowledgegraph/KnowledgeGraphSection';
import LogicSummaryPanel from './LogicSummaryPanel';
import LogicFindingsExplorer from './LogicFindingsExplorer';
import { AIAnalystPanel } from './AIAnalystPanel';
import { QADashboardPanel } from './QADashboardPanel';
import { TestEngineDashboardPanel } from './TestEngineDashboardPanel';
import ExecutionDashboardPanel from './ExecutionDashboardPanel';
import DefectDashboardPanel from './DefectDashboardPanel';
import RepairDashboardPanel from './RepairDashboardPanel';
import QualityDashboardPanel from './QualityDashboardPanel';
import ReleaseDashboardPanel from './ReleaseDashboardPanel';
import RuntimeDashboardPanel from './RuntimeDashboardPanel';
import PredictiveDashboardPanel from './PredictiveDashboardPanel';

interface ScanTabContainerProps {
  scanId: string;
  repositoryId: string;
  manifest: any;
  astSummary: any;
  parserStatus: any[];
  files: any[];
  resolutionSummary: any;
  symbolList: any[];
  moduleList: any[];
  dependencyList: any[];
  callGraphSummary: any;
  callSites: any[];
  callEdges: any[];
  cfgSummary: any;
  dataFlowSummary: any;
  uckgSummary: any;
  logicSummary: any;
  logicFindings: any[];
}

const TABS = [
  { id: 'all', label: 'All 18 Phases', icon: LayoutGrid, count: 'P1-P18' },
  { id: 'code-intel', label: 'Code Intelligence', icon: Code2, count: 'P1-P7' },
  { id: 'logic-ai', label: 'Logic & AI Reasoning', icon: BrainCircuit, count: 'P8-P9' },
  { id: 'qa-tests', label: 'QA & Test Execution', icon: ShieldCheck, count: 'P10-P12' },
  { id: 'defect-repair', label: 'Defects & Repair', icon: Bug, count: 'P13-P14' },
  { id: 'release-quality', label: 'CQI & Release', icon: Rocket, count: 'P15-P16' },
  { id: 'runtime-predictive', label: 'Runtime & Predictive', icon: TrendingUp, count: 'P17-P18' },
];

export default function ScanTabContainer(props: ScanTabContainerProps) {
  const [activeTab, setActiveTab] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');

  const renderCodeIntelligence = () => (
    <div className="space-y-8">
      {/* Phase 2: AST */}
      <section className="space-y-6">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <Code2 className="w-5 h-5 text-indigo-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 2: Universal Multi-Language AST Parsing</h2>
        </div>
        <ASTSummaryPanel summary={props.astSummary} />

        {props.parserStatus.length > 0 && <ParserStatusTable entries={props.parserStatus} />}

        <FileExplorer scanId={props.scanId} />

      </section>

      {/* Phase 3: Symbols */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <GitFork className="w-5 h-5 text-purple-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 3: Cross-Language Symbol Resolution</h2>
        </div>
        <ResolutionSummaryPanel summary={props.resolutionSummary} />
        <SymbolExplorer symbols={props.symbolList} />
        <ModuleDependencyView modules={props.moduleList} dependencies={props.dependencyList} />

      </section>

      {/* Phase 4: Call Graph */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <Workflow className="w-5 h-5 text-cyan-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 4: Call Graph Intelligence Engine</h2>
        </div>
        <CallGraphSummaryPanel summary={props.callGraphSummary} />
        <CallGraphExplorer callSites={props.callSites} callEdges={props.callEdges} />

      </section>

      {/* Phase 5: CFG */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <Zap className="w-5 h-5 text-amber-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 5: Control Flow Graph (CFG) Engine</h2>
        </div>
        <CFGSummaryPanel summary={props.cfgSummary} />
        <CFGExplorer scanId={props.scanId} />
      </section>

      {/* Phase 6: Data Flow */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <Activity className="w-5 h-5 text-emerald-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 6: Data Flow Analysis Engine</h2>
        </div>
        <DataFlowSummaryPanel summary={props.dataFlowSummary} />
        <DataFlowExplorer scanId={props.scanId} />
      </section>

      {/* Phase 7: UCKG */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <Network className="w-5 h-5 text-indigo-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 7: Unified Code Knowledge Graph (UCKG)</h2>
        </div>
        <KnowledgeGraphSection scanId={props.scanId} summary={props.uckgSummary} />
      </section>
    </div>
  );

  const renderLogicAndAI = () => (
    <div className="space-y-8">
      {/* Phase 8: Logic Intelligence */}
      <section className="space-y-6">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <BrainCircuit className="w-5 h-5 text-purple-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 8: Logic Intelligence & Vulnerability Engine</h2>
        </div>
        <LogicSummaryPanel summary={props.logicSummary} />
        <LogicFindingsExplorer scanId={props.scanId} initialFindings={props.logicFindings} />
      </section>


      {/* Phase 9: AI Reasoning */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <div className="flex items-center gap-2 pb-2 border-b border-slate-800">
          <Sparkles className="w-5 h-5 text-pink-400" />
          <h2 className="text-lg font-bold text-slate-100">Phase 9: AI Code Reasoning & Grounding Engine</h2>
        </div>
        <AIAnalystPanel scanId={props.scanId} />

      </section>
    </div>
  );

  const renderQATests = () => (
    <div className="space-y-8">
      {/* Phase 10: QA Intelligence */}
      <section className="space-y-6">
        <QADashboardPanel scanId={props.scanId} />
      </section>

      {/* Phase 11: Intelligent Test Engine */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <TestEngineDashboardPanel scanId={props.scanId} />
      </section>

      {/* Phase 12: Secure Execution */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <ExecutionDashboardPanel scanId={props.scanId} />
      </section>
    </div>
  );

  const renderDefectRepair = () => (
    <div className="space-y-8">
      {/* Phase 13: Defect Intelligence */}
      <section className="space-y-6">
        <DefectDashboardPanel scanId={props.scanId} />
      </section>

      {/* Phase 14: Intelligent Repair */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <RepairDashboardPanel scanId={props.scanId} />
      </section>
    </div>
  );

  const renderReleaseQuality = () => (
    <div className="space-y-8">
      {/* Phase 15: CQI */}
      <section className="space-y-6">
        <QualityDashboardPanel scanId={props.scanId} />
      </section>

      {/* Phase 16: Release Intelligence */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <ReleaseDashboardPanel scanId={props.scanId} />
      </section>
    </div>
  );

  const renderRuntimePredictive = () => (
    <div className="space-y-8">
      {/* Phase 17: Production Runtime */}
      <section className="space-y-6">
        <RuntimeDashboardPanel scanId={props.scanId} />
      </section>

      {/* Phase 18: Predictive Quality */}
      <section className="space-y-6 pt-6 border-t border-slate-800/80">
        <PredictiveDashboardPanel scanId={props.scanId} />
      </section>
    </div>
  );

  return (
    <div className="space-y-6">
      {/* Sticky Tab Navigation Bar */}
      <div className="sticky top-0 z-40 bg-slate-950/90 backdrop-blur-xl border border-slate-800/80 rounded-2xl p-2 shadow-2xl overflow-hidden">
        <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar scroll-smooth flex-nowrap py-0.5 px-0.5">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-3.5 py-2.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all duration-200 cursor-pointer flex-shrink-0 ${
                  isActive
                    ? 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white shadow-lg shadow-purple-900/40 border border-purple-400/40 scale-[1.02]'
                    : 'text-slate-400 hover:text-slate-100 hover:bg-slate-900/90 border border-transparent hover:border-slate-800'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                <span>{tab.label}</span>
                <span
                  className={`px-2 py-0.5 text-[10px] font-mono font-bold rounded-full ${
                    isActive ? 'bg-white/20 text-white' : 'bg-slate-800 text-slate-400'
                  }`}
                >
                  {tab.count}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Content Area based on Selected Tab */}
      <div className="transition-all duration-300">
        {activeTab === 'all' && (
          <div className="space-y-12">
            {renderCodeIntelligence()}
            {renderLogicAndAI()}
            {renderQATests()}
            {renderDefectRepair()}
            {renderReleaseQuality()}
            {renderRuntimePredictive()}
          </div>
        )}

        {activeTab === 'code-intel' && renderCodeIntelligence()}
        {activeTab === 'logic-ai' && renderLogicAndAI()}
        {activeTab === 'qa-tests' && renderQATests()}
        {activeTab === 'defect-repair' && renderDefectRepair()}
        {activeTab === 'release-quality' && renderReleaseQuality()}
        {activeTab === 'runtime-predictive' && renderRuntimePredictive()}
      </div>
    </div>
  );
}
