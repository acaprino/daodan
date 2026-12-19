// Shared inspector body for a chosen relation, including contracted `… via` arrows with hidden nodes and intermediate proofs.
import { Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList } from '@acaprino/sigrid/components';
import { Listed } from './listed.tsx';
import type { Evidence } from './projection.ts';
import { SiteText } from './site.tsx';
import type { OpenSite } from './site.tsx';
import { MORE, plural, proofLabel, relationCounts } from './words.ts';

export type DetailEdge = {
  id?: string;
  source: string;
  target: string;
  counts: Record<string, number>;
  status?: string;
  generators?: string[];
  conflict?: boolean;
  evidence: Evidence[];
  through?: string[];
  steps?: DetailEdge[];
  profile?: string;
  condition?: string;
};

const siteOf = (at: Evidence): string => `${at.path}${at.line ? `:${at.line}` : ''}`;

export function EdgeDetailsContent({ edge, nameOf, onOpenSite }: { edge: DetailEdge; nameOf: (id: string) => string; onOpenSite?: OpenSite | undefined }) {
  const through = edge.through ?? [];
  const steps = edge.steps ?? [];
  return <>
    <DescriptionList items={[
      { name: 'Relazioni', value: relationCounts(edge.counts) || '—' },
      { name: 'Stato', value: proofLabel(edge.status, edge.conflict, edge.generators) || 'dal codice' },
      edge.profile ? { name: 'Profilo', value: edge.profile } : null,
      edge.condition ? { name: 'Condizione', value: edge.condition } : null,
      through.length > 0 ? { name: 'Attraversa', value: plural(through.length, 'nodo nascosto', 'nodi nascosti') } : null,
    ]} />
    {through.length > 0 && <Section title="Nodi nascosti attraversati" level={3} icon={<Icon name="layers" />}>
      <Listed label="Nodi nascosti attraversati" more={MORE.links}
        items={through.map(id => <Text pre>{nameOf(id)}</Text>)} />
    </Section>}
    {steps.length > 0 && <Section title="Passaggi intermedi" level={3} icon={<Icon name="listOrdered" />}>
      <Listed ordered label="Passaggi intermedi" more={MORE.steps} items={steps.map(step => {
        const meta = [relationCounts(step.counts), proofLabel(step.status, step.conflict, step.generators)].filter(Boolean).join(' · ');
        return <>
          <Text pre>{nameOf(step.source)} → {nameOf(step.target)}{meta && <Text variant="muted"> {meta}</Text>}</Text>
          {step.evidence.map((at, index) => <SiteText key={index} site={siteOf(at)} onOpen={onOpenSite} />)}
        </>;
      })} />
    </Section>}
    {steps.length === 0 && edge.evidence.length > 0 && <Section title="Evidenze" level={3} icon={<Icon name="quote" />}>
      <Listed label="Evidenze" more={MORE.evidence}
        items={edge.evidence.map(at => <SiteText site={siteOf(at)} onOpen={onOpenSite} />)} />
    </Section>}
  </>;
}
