// The problems found in the run, the worst first: each opens its file at its line, with what is known of it in the details.
import { useMemo } from 'react';
import { Badge, Button, Cluster, Column, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { ItemGroup, ItemList, ItemRow, Note } from '@acaprino/sigrid/components';
import { gapText } from '../src/requests.ts';
import { Failed, Loading } from '../src/states.tsx';
import { plural } from '../src/words.ts';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { LEVELS, ORIGIN, problemGroups, problemsOf } from './problems.ts';
import type { Problem } from './problems.ts';
import { model, useModelSlice } from './use-model.ts';

export const PROBLEM = 'code.problem';

export function useProblems(): Problem[] {
  const findings = useModelSlice(s => s.findings), security = useModelSlice(s => s.security);
  return useMemo(() => problemsOf(findings, security), [findings, security]);
}

function About({ problem }: { problem: Problem }) {
  const level = LEVELS.find(item => item.level === problem.level)!;
  return <Column gap="lg">
    <Cluster><Badge variant="secondary" tone={level.tone}>{problem.level === 'unknown' ? level.group : `Gravità: ${level.one}`}</Badge><Badge variant="secondary">{ORIGIN[problem.origin]}</Badge></Cluster>
    {problem.origin === 'review' && <Text variant="soft" pre>{problem.about}</Text>}
    {problem.texts.map(part => <Section key={part.title} title={part.title} level={3} gap="xs"><Text as="p" pre>{part.text}</Text></Section>)}
  </Column>;
}
export const problemDetail = (problem: Problem): Detail =>
  ({ id: PROBLEM, key: problem.key, title: 'Problema', icon: 'alert', name: problem.title, content: <About problem={problem} /> });

export function ProblemsList() {
  const problems = useProblems(), chosen = useModelSlice(s => s.problem), { show } = useFrame();
  const findings = useModelSlice(s => s.findings), findingsError = useModelSlice(s => s.findingsError), securityError = useModelSlice(s => s.securityError);
  const security = useModelSlice(s => s.security);
  const open = (problem: Problem) => { model.showProblem(problem.key, problem.file, problem.line); show(problemDetail(problem)); };
  if (!findings && !findingsError) return <Column pad="sm"><Loading label="Lettura dei problemi…" /></Column>;
  const gaps = findings?.gaps ?? [];
  return <Column pad="sm" gap="lg">
    {findingsError && <Failed title="Review non lette." cause={findingsError} retry={model.refreshProblems} />}
    {securityError && <Failed title="Dipendenze non verificate." cause={securityError} retry={model.refreshProblems} />}
    {problemGroups(problems).map(group => <ItemGroup key={group.level} title={group.group} level={3} count={group.rows.length}>
      <ItemList aria-label={group.group}>{group.rows.map(problem => <ItemRow key={problem.key} title={problem.title} wrapTitle
        leading={<Icon name={problem.origin === 'review' ? 'alert' : 'package'} />} description={problem.about}
        current={problem.key === chosen} onClick={() => open(problem)} />)}</ItemList>
    </ItemGroup>)}
    {!problems.length && !findingsError && !securityError && <Text as="p" variant="muted">Nessun problema registrato. Compaiono qui i risultati delle Senior Review concluse e gli avvisi sulle dipendenze.</Text>}
    {security && security.state !== 'ready' && <Note tone="warning" announce={false} title={security.state === 'partial' ? 'Dipendenze verificate in parte' : 'Dipendenze non verificate'} />}
    {gaps.length > 0 && <Note tone="warning" announce={false} title={plural(gaps.length, 'parte non controllata', 'parti non controllate')} items={gaps.map(gapText)} />}
    <Cluster><Button variant="ghost" size="sm" onClick={model.refreshProblems}><Icon name="refresh" />Aggiorna</Button></Cluster>
  </Column>;
}
