// The repository: its address, whether it can be read, the branch to analyse and whether its analysis runs the project's commands; the project in use; and what the analysis may do.
import { useEffect, useRef } from 'react';
import type { ReactNode } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Badge, Button, Card, Cluster, Column, Grid, Icon, Input, Progress, Section, Select, Switch, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, FormField, Note, SettingRow } from '@acaprino/sigrid/components';
import { Listed } from '../src/listed.tsx';
import { Failed } from '../src/states.tsx';
import { MORE } from '../src/words.ts';
import { waitingHosts } from './egress.ts';
import { engineDestination, engineProfileOptions, selectedAnalysisProfile } from './engine.ts';
import { useFrame } from './frame.tsx';
import { permissions, planOf } from './plan.ts';
import { FileAuthors, OpenProjectDrop } from './project-screen.tsx';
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
        <FileAuthors />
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
  const { go } = useFrame();
  const goOn = useGoOn();
  const harnessesLoaded = useRef(false);
  useEffect(() => {
    if (!harnessesLoaded.current && !s.harnesses) {
      harnessesLoaded.current = true;
      void model.loadHarnesses();
    }
  }, [s.harnesses]);
  const c = ctx(s), repo = accessible(s), same = sameChoice(s), busy = isPreparing(s) || s.selecting;
  const feedback = accessFeedback(s.checked), work = preparation(s.server?.job);
  const engine = s.server?.engine, profiles = engine?.profiles ?? [];
  const chosenProfile = selectedAnalysisProfile(s);
  const profileChoices = engineProfileOptions(profiles, false);
  // The field is there from the start: what follows it stays where it is when the branches come. Until then it shows the branch in use.
  const branches = repo?.branches ?? (same && c ? [{ name: c.branch, commit: c.commit }] : []);
  useFocusKept(repo !== null);  // «Cambia branch» goes once they are read
  return <Step stage="repository" line={c ? "Quale repository GitHub vuoi analizzare?" : "Scegli una repository pubblica o apri un progetto salvato."} path={path}>
    <Column gap="xl">
      <Grid min="lg" gap="lg">
        <Card as="section" aria-label="Repository da analizzare">
          <Section title="Analizza una repository GitHub" level={3} icon={<Icon name="globe" />} gap="lg">
            <form id={STEP_FORM} noValidate onSubmit={event => { event.preventDefault(); goOn(); }}>
              <Column gap="lg">
                <FormField label="URL GitHub" error={s.checkError} help="Daodan legge il branch scelto in sola lettura. Il codice del progetto viene eseguito solo nel container.">
                  <Input type="url" placeholder="https://github.com/proprietario/repository" value={s.kept.repositoryUrl}
                    onChange={event => model.setRepositoryUrl(event.target.value)} />
                </FormField>
                <FormField label="Branch da analizzare" help="Viene proposto main, poi master, altrimenti il predefinito della repository.">
                  <Select disabled={busy || !repo} value={repo ? s.branch : c?.branch ?? ''} placeholder="Prima verifica l’accesso" onValueChange={model.setBranch}
                    options={branches.map(b => ({ value: b.name, label: [b.name, short(b.commit), b.name === repo?.default && 'predefinito'].filter(Boolean).join(' · ') }))} />
                </FormField>
                {profileChoices.length > 0 ? <FormField label="Profilo IA"
                  help="L’IA è attiva di default per consolidare moduli, comandi, collegamenti, flussi e schede. Scegli il profilo da usare per questa analisi.">
                  <Column gap="sm">
                    <Select disabled={busy} value={chosenProfile} placeholder="Scegli un profilo IA…"
                      options={profileChoices} onValueChange={model.pickAnalysisProfile} />
                    <Cluster>
                      <Button type="button" variant="outline" size="sm" disabled={busy} onClick={() => go(model.chooseEngine)}>
                        <Icon name="sliders" />Gestisci profili IA
                      </Button>
                    </Cluster>
                  </Column>
                </FormField> : engine?.engine ? <FormField label="Profilo IA" help="L’IA è attiva per questa analisi.">
                  <Cluster>
                    <Badge variant="secondary" tone="success">{engine.profile_label || engineDestination(engine)}</Badge>
                    <Button type="button" variant="outline" size="sm" disabled={busy} onClick={() => go(model.chooseEngine)}>
                      <Icon name="sliders" />Gestisci profili IA
                    </Button>
                  </Cluster>
                </FormField> : <Note tone="warning" title="Configura un profilo IA per il primo avvio"
                  actions={<Button type="button" variant="outline" size="sm" disabled={busy} onClick={() => go(model.chooseEngine)}>
                    <Icon name="ai" />Configura profilo IA
                  </Button>}>
                  <Text>Aggiungi Codex, Claude Code o uno o più endpoint OpenAI/API: Daodan userà il profilo scelto in ogni passo dell’analisi.</Text>
                </Note>}
                <SettingRow label="Esegui i test e le app del progetto"
                  description="Daodan registra le chiamate e preme i controlli delle app nel container. Disattiva questa opzione per limitarti alla mappa statica."
                  control={<Switch aria-label="Esegui i test e le app del progetto" disabled={busy} checked={s.kept.dynamicStep}
                    onCheckedChange={dynamicStep => model.keep({ dynamicStep })} />} />
              </Column>
            </form>
            {same && !repo && repositorySlug(s.kept.repositoryUrl) !== null && <Cluster>
              <Button variant="outline" loading={s.checking} disabled={busy} onClick={() => { model.verifyRepositoryUrl(); }}>Cambia branch</Button>
            </Cluster>}
            {feedback && <Note tone={feedback.tone} title={feedback.title}>{feedback.message}</Note>}
            {c && !same && s.kept.repositoryUrl.trim() && <Note title="Che cosa riparte">{RESTART}</Note>}
            {work?.state === 'preparing' && <Column aria-busy>
              <Text>Preparazione in corso: {[work.step, work.detail].filter(Boolean).join(' · ')}.</Text>
              <Progress aria-label="Preparazione in corso" value={null} />
            </Column>}
            {work?.state === 'failed' && <Failed title={`Preparazione non riuscita (${work.step}).`} cause={work.detail} />}
            {s.selectError && <Failed title="Selezione non riuscita." cause={s.selectError} />}
          </Section>
        </Card>
        {(c || busy) && <ProjectInUse />}
        <Card as="section" aria-label="Apri un file .daodan">
          <Section title="Apri un file .daodan" level={3} icon={<Icon name="upload" />} gap="lg">
            <Text as="p" variant="soft">Consulta il grafo e la cronologia senza avviare un’altra analisi.</Text>
            <OpenProjectDrop />
          </Section>
        </Card>
      </Grid>
      {c && <Permissions />}
    </Column>
  </Step>;
}
