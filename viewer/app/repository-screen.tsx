// The repository: its address, whether it can be read, the branch to analyse and whether its analysis runs the project's commands; the project in use; and what the analysis may do.
import type { ReactNode } from 'react';
import { Badge, Button, Card, Cluster, Column, Grid, Icon, Input, Progress, Section, Select, Switch, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, FormField, Note, SettingRow } from '@acaprino/sigrid/components';
import { Listed } from '../src/listed.tsx';
import { Failed } from '../src/states.tsx';
import { MORE, plural } from '../src/words.ts';
import { waitingHosts } from './egress.ts';
import { useFrame } from './frame.tsx';
import { permissions, planOf } from './plan.ts';
import { OpenProjectDrop } from './project-screen.tsx';
import { accessFeedback, accessible, isPreparing, preparation, repositoryContext, repositorySlug, RESTART, sameChoice, short } from './repository.ts';
import { ctx, isOpenedFile } from './snapshot.ts';
import { Step, STEP_FORM, useGoOn } from './step.tsx';
import { model, useModel } from './use-model.ts';

// The project in use: its repository, branch, commit and run (or opened `.daodan` file), to read and copy.
function ProjectInUse() {
  const s = useModel();
  const { go } = useFrame();
  const c = ctx(s), opened = isOpenedFile(s);
  return <Card as="section" aria-label="Progetto attivo">
    <Section title="Progetto attivo" level={3} icon={<Icon name="branch" />} gap="lg" end={c && <Badge variant="secondary" tone="success">{opened ? 'File aperto' : 'Pronto'}</Badge>}>
      {c ? <Column data-selectable="">
        <DescriptionList aria-label="Contesto attivo" items={repositoryContext(s).map(fact => ({ ...fact, code: true }))} />
        <Text as="p" variant="note">{opened
          ? 'File di progetto aperto dal disco. Le modifiche a mano si salvano nella copia locale; usa i comandi per salvarne una copia.'
          : 'Copia in sola lettura. Se cambi branch o repository l’analisi riparte e riusa i risultati ancora validi.'}</Text>
        {opened && <Cluster><Button variant="outline" size="sm" onClick={() => go(model.showFullGraph)}><Icon name="graph" />Apri il grafo</Button></Cluster>}
      </Column> : <Text as="p" variant="muted">{isPreparing(s) ? 'Preparazione in corso: il progetto sarà pronto quando il branch è stato scaricato.'
        : 'Nessuna repository selezionata sul server.'}</Text>}
    </Section>
  </Card>;
}

// What the analysis may reach and where it runs, once a project is chosen (the plan is of one).
function Permissions() {
  const s = useModel();
  const { ask } = useFrame();
  const policy = planOf(s)?.policy, waiting = waitingHosts(s.server?.egress);
  if (!policy) return null;
  const box = (title: string, icon: ReactNode, children: ReactNode) => <Card key={title} as="section" aria-label={title} gap="sm">
    <Cluster wrap={false}>{icon}<Text variant="strong">{title}</Text></Cluster>
    {children}
  </Card>;
  const hosts = (label: string, list: readonly string[]) => <Listed label={label} first={5} more={MORE.hosts} items={list.map(host => <Text mono>{host}</Text>)} />;
  return <Section title="Permessi dell’analisi" level={3} icon={<Icon name="gateway" />} gap="md">
    <Grid min="sm" data-selectable="">
      {waiting.length > 0 && box('In attesa della tua risposta', <Icon name="alert" />, <>
        {hosts('In attesa della tua risposta', waiting)}
        <Cluster><Button variant="outline" size="sm" onClick={ask}>Rispondi</Button></Cluster>
      </>)}
      {permissions(policy).map(({ title, icon, hosts: list, text }) =>
        box(title, <Icon name={icon} />, list.length ? hosts(title, list) : <Text variant="soft">{text}</Text>))}
    </Grid>
    <Text as="p" variant="note">Ogni altro host chiede la tua risposta in questa app. Ogni azione dice se esegue il codice del progetto, dove e con quale rete.</Text>
  </Section>;
}

export function RepositoryScreen({ path }: { path: ReactNode }) {
  const s = useModel();
  const goOn = useGoOn();
  const c = ctx(s), repo = accessible(s), same = sameChoice(s), busy = isPreparing(s) || s.selecting;
  const feedback = accessFeedback(s.checked), work = preparation(s.server?.job);
  const help = repo && `Viene proposto main, poi master, altrimenti il predefinito (${repo.default || '—'}). ${plural(repo.branches.length, 'branch letto', 'branch letti')} ora da GitHub.`;
  return <Step stage="repository" line="Quale repository GitHub vuoi analizzare?" path={path}>
    <Column gap="xl">
      <Grid min="lg" gap="lg">
        <Card as="section" aria-label="Repository da analizzare">
          <Section title="Repository da analizzare" level={3} icon={<Icon name="globe" />} gap="lg">
            <form id={STEP_FORM} noValidate onSubmit={event => { event.preventDefault(); goOn(); }}>
              <Column gap="lg">
                <FormField label="URL GitHub" error={s.checkError} help="Solo repository pubbliche. Su questo computer non viene eseguito nulla del progetto.">
                  <Input type="url" placeholder="https://github.com/proprietario/repository" value={s.kept.repositoryUrl}
                    onChange={event => model.setRepositoryUrl(event.target.value)} />
                </FormField>
                {repo && <FormField label="Branch da analizzare" help={help}>
                  <Select disabled={busy} value={s.branch} onValueChange={model.setBranch}
                    options={repo.branches.map(b => ({ value: b.name, label: `${b.name} · ${short(b.commit)}` }))} />
                </FormField>}
                <SettingRow label="Esegui i test e le app del progetto"
                  description="Nel container di Daodan, mai su questo computer: l’analisi osserva le chiamate dei test e preme i controlli delle app. Spento prima dell’avvio, il grafo resta quello statico."
                  control={<Switch aria-label="Esegui i test e le app del progetto" disabled={busy} checked={s.kept.dynamicStep}
                    onCheckedChange={dynamicStep => model.keep({ dynamicStep })} />} />
              </Column>
            </form>
            {same && !repo && repositorySlug(s.kept.repositoryUrl) !== null && <Cluster>
              <Button variant="outline" loading={s.checking} disabled={busy} onClick={() => { model.verifyRepositoryUrl(); }}>Cambia branch</Button>
            </Cluster>}
            {feedback && <Note tone={feedback.tone} title={feedback.title}>{feedback.message}</Note>}
            {c && !same && <Note title="Che cosa riparte">{RESTART}</Note>}
            {work?.state === 'preparing' && <Column aria-busy>
              <Text>Preparazione in corso: {[work.step, work.detail].filter(Boolean).join(' · ')}.</Text>
              <Progress aria-label="Preparazione in corso" value={null} />
            </Column>}
            {work?.state === 'failed' && <Failed title={`Preparazione non riuscita (${work.step}).`} cause={work.detail} />}
            {s.selectError && <Failed title="Selezione non riuscita." cause={s.selectError} />}
          </Section>
        </Card>
        <ProjectInUse />
      </Grid>
      <Card as="section" aria-label="Apri un file .daodan">
        <Section title="Apri un file .daodan" level={3} icon={<Icon name="upload" />} gap="lg">
          <Text as="p" variant="soft">Apri un file di progetto già esistente per vederne il contenuto nell’app, senza avviare una nuova analisi.</Text>
          <OpenProjectDrop />
        </Section>
      </Card>
      {c && <Permissions />}
      <Grid min="lg" gap="lg">
        <Section title="Come funziona" level={3} icon={<Icon name="info" />}>
          <Text as="p" variant="soft">Daodan scarica il branch scelto in sola lettura e avvia l’analisi quando è pronto.</Text>
        </Section>
        <Section title="Accesso GitHub" level={3} icon={<Icon name="key" />} end={<Badge variant="secondary">Non connesso</Badge>}>
          <Text as="p" variant="soft">L’accesso con account non è ancora disponibile: per ora si analizzano solo repository pubbliche. Un accesso negato non dimostra che la repository sia privata: può non esistere.</Text>
        </Section>
      </Grid>
    </Column>
  </Step>;
}
