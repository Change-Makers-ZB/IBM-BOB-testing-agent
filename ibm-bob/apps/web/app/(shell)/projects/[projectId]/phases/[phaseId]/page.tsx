import PhaseReportViewPanel from './PhaseReportViewPanel';

interface Props {
  params: {
    projectId: string;
    phaseId: string;
  };
}

export default function PhaseReportPage({ params }: Props) {
  return <PhaseReportViewPanel projectId={params.projectId} phaseId={params.phaseId} />;
}
