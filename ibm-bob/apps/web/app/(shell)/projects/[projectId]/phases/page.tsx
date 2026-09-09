import PhasesDashboardPanel from './PhasesDashboardPanel';

interface Props {
  params: {
    projectId: string;
  };
}

export default function ProjectPhasesPage({ params }: Props) {
  return <PhasesDashboardPanel projectId={params.projectId} />;
}
