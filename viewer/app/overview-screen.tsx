// The overview: the run at a glance, before any of it is read closely. How much there is, how sure the relations are, where the code
// is, and the ways in: the groups the most relations go through, the flows, the files.
import { useMemo } from 'react';
import { Badge, Button, Card, Cell, Cluster, Column, Grid, Icon, Section, Text } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty, ItemList, ItemRow, Metric, Note } from '@acaprino/sigrid/components';
import { BarChart, FileMap, PieChart } from '@acaprino/sigrid/chart';
import { FLOW_ICON } from '../src/icons.ts';
import { Mark } from '../src/mark.tsx';
import { flowLine } from '../src/names.ts';
import { Failed, Loading } from '../src/states.tsx';
import { number, plural } from '../src/words.ts';
import { siteOf } from './code.ts';
import { ScreenPanel, useFrame } from './frame.tsx';
import { isUncertain } from './graph.ts';
import { gapRows, planOf } from './plan.ts';
import { Gaps, RunName } from './provenance.tsx';
import type { Graph } from './graph.ts';
import { categoryName, technologyRows } from './premap.ts';
import { hubs, kindShares, languageLines, proofShares } from './overview.ts';
import { problemsOf, problemSummary } from './problems.ts';
import { complete, ctx, isOpenedFile, slug } from './snapshot.ts';
import type { Premap } from './snapshot.ts';
import { GraphFailed, NoGroups } from './states.tsx';
import { model, useModelSlice } from './use-model.ts';
import { useNarrow } from './work.tsx';

const FLOWS = 6, TECHNOLOGIES = 8;
const muted = (text: string) => <Text as="p" variant="muted">{text}</Text>;

// The ways into the two graphs, in the head. The plan can be inspected before the code graph exists. A saved graph may have no plan.
function GraphLinks({ graph }: { graph: Graph | null }) {
  const { go } = useFrame();
  const plan = useModelSlice(planOf), done = useModelSlice(complete), opened = useModelSlice(isOpenedFile);
  return <>
    {plan ? <Button variant="outline" size="sm" onClick={() => go(() => model.setPlanGraph(true))}><Icon name="structure" />Grafo del piano</Button>
      : !done && !opened && <Button variant="outline" size="sm" onClick={() => go(() => model.navigate('analysis'))}>Vai all’analisi</Button>}
    {!!graph?.nodes.length && <Button size="sm" onClick={() => go(model.showFullGraph)}><Icon name="graph" />Grafo del codice</Button>}
  </>;
}

// What asks to be looked at, before the figures: each row leads where it is dealt with. What there is none of has no row.
function Attention({ graph }: { graph: Graph | null }) {
  const { go, show } = useFrame();
  const opened = useModelSlice(isOpenedFile), gaps = useModelSlice(s => gapRows(s).length);
  const findings = useModelSlice(s => s.findings), error = useModelSlice(s => s.findingsError);
  const advisories = useModelSlice(s => { const found = planOf(s)?.steps.find(step => step.id === 'check_dependencies')?.security; return found && found.state !== 'unavailable' ? found.findings : 0; });
  const review = useMemo(() => problemsOf(findings, null), [findings]);
  const uncertain = graph?.edges.filter(isUncertain).length ?? 0;
  const problems = () => go(() => model.showCode('problems'));
  return <Section title="Da guardare" level={3} gap="xs">
    <ItemList flush aria-label="Da guardare" divided>
      {review.length > 0 && <ItemRow leading={<Icon name="alert" />} title={plural(review.length, 'problema dalla review', 'problemi dalla review')} description={problemSummary(review)} onClick={problems} />}
      {error && <ItemRow leading={<Icon name="alert" />} title="Risultati delle review non letti" description={error} onClick={problems} />}
      {advisories > 0 && <ItemRow leading={<Icon name="package" />} title={plural(advisories, 'avviso sulle dipendenze', 'avvisi sulle dipendenze')} description="Pacchetti con una segnalazione pubblicata" onClick={problems} />}
      {gaps > 0 && <ItemRow leading={<Icon name="help" />} title={plural(gaps, 'informazione mancante', 'informazioni mancanti')} description="Che cosa l’analisi non ha potuto leggere"
        onClick={() => show({ id: 'overview.gaps', title: 'Che cosa manca', icon: 'alert', name: <RunName />, content: <Gaps /> })} />}
      {uncertain > 0 && <ItemRow leading={<Icon name="link" />} title={plural(uncertain, 'relazione incerta', 'relazioni incerte')} description="Collegamenti con una prova insufficiente" onClick={() => go(model.showFullGraph)} />}
      {!opened && <ItemRow leading={<Icon name="history" />} title="Modifiche recenti" description="Che cosa cambia rispetto al commit precedente" onClick={() => go(() => model.showCode('changes'))} />}
    </ItemList>
    {opened && !gaps && !uncertain && muted('Niente da segnalare in questo file.')}
  </Section>;
}

function Figures({ graph, premap }: { graph: Graph; premap: Premap | null }) {
  const flows = useModelSlice(s => s.flows.length);
  const narrow = useNarrow();
  const external = graph.nodes.filter(node => node.location === 'external').length;
  const figures: [string, number][] = [
    ['File analizzati', graph.files], ['Nodi interni', graph.nodes.length - external], ['Nodi esterni', external],
    ['Relazioni', graph.edges.length], ['Flussi', flows],
  ];
  if (premap) figures.push(['Linguaggi', premap.languages.length]);
  const half = Math.ceil(figures.length / 2);
  return narrow ? <Grid role="group" aria-label="Cifre del run" min="xs" maxColumns={2} gap="lg">{[figures.slice(0, half), figures.slice(half)].map((part, at) =>
      <DescriptionList key={at} values="end" items={part.map(([name, value]) => ({ name, value: number(value) }))} />)}</Grid>
    : <Grid min="xs" gap="md">{figures.map(([name, value]) => <Metric key={name} variant="plain" label={name} value={number(value)} />)}</Grid>;
}

function Relations({ graph }: { graph: Graph }) {
  const proof = useMemo(() => proofShares(graph), [graph]), kinds = useMemo(() => kindShares(graph), [graph]);
  return <Card title="Relazioni" description="Come sono state identificate">
    {proof.length === 1 ? <DescriptionList items={[{ name: proof[0].name, value: number(proof[0].value) }]} />
      : proof.length > 1 ? <PieChart aria-label="Relazioni per prova" data={proof} centerValue={number(graph.edges.length)} centerLabel="relazioni" height={200}
        formatValue={value => plural(value, 'relazione', 'relazioni')} /> : muted('Nessuna relazione tra i gruppi.')}
    {kinds.length > 0 && <Column gap="sm">
      <Text variant="strong">Occorrenze per tipo</Text>
      <Text variant="muted">Una relazione può includere più occorrenze.</Text>
      <Cluster>{kinds.map(kind => <Badge key={kind.name} variant="secondary">{kind.name} · {number(kind.value)}</Badge>)}</Cluster>
    </Column>}
  </Card>;
}

function CodeMap({ premap }: { premap: Premap }) {
  const { go } = useFrame();
  const files = useMemo(() => premap.files.filter(file => (file.lines ?? 0) > 0).map(file => ({ path: file.path, size: file.lines!, ...(file.language ? { kind: file.language } : {}) })), [premap]);
  const languages = useMemo(() => languageLines(premap), [premap]);
  return <>
    <Card title="Linguaggi" description="Righe di codice per linguaggio.">
      {languages.length > 0 ? <BarChart aria-label="Righe per linguaggio" data={languages} xKey="language" horizontal height={Math.max(160, languages.length * 32 + 48)}
        series={[{ key: 'righe', label: 'Righe' }]} formatValue={value => number(value)} /> : muted('Nessun linguaggio riconosciuto.')}
    </Card>
    <Cell span="full"><Card title="Dove sta il codice" description="Ogni file pesa quanto le sue righe. Premi un file per leggerlo.">
      {files.length > 0 ? <FileMap aria-label="Mappa del codice" files={files} height={260} formatValue={value => plural(value, 'riga', 'righe')}
        onSelect={path => go(() => model.openCode(path))} /> : muted('Nessun file con righe contate.')}
    </Card></Cell>
  </>;
}

function Hubs({ graph }: { graph: Graph }) {
  const { go } = useFrame();
  const rows = useMemo(() => hubs(graph), [graph]);
  return <Card title="Snodi" description="I nodi con più collegamenti">
    {rows.length > 0 ? <ItemList flush aria-label="Snodi">{rows.map(hub =>
      <ItemRow key={hub.id} leading={<Mark image={model.markUrl(hub.mark)} icon={hub.external ? 'globe' : 'structure'} />} title={hub.name}
        description={[hub.external ? 'esterno' : plural(hub.files, 'file', 'file'), `${hub.incoming} in entrata`, `${hub.outgoing} in uscita`].join(' · ')}
        onClick={() => go(() => model.showNode(hub.id))} />)}</ItemList> : muted('Nessun gruppo è collegato a un altro.')}
  </Card>;
}

function Flows() {
  const { go } = useFrame();
  const flows = useModelSlice(s => s.flows), loading = useModelSlice(s => s.flowsLoading), error = useModelSlice(s => s.flowsError);
  const opened = useModelSlice(isOpenedFile);  // a project file opened alone has no source to read
  return <Card title="Flussi" description="Percorsi a partire da un punto d’ingresso"
    end={flows.length > FLOWS && <Button variant="ghost" size="sm" onClick={() => go(() => model.showFullGraph())}>Tutti i {number(flows.length)}</Button>}>
    {error ? <Failed title="Flussi non letti." cause={error} retry={model.retryFlows} />
      : loading && !flows.length ? <Loading label="Lettura dei flussi…" />
      : flows.length > 0 ? <ItemList flush aria-label="Flussi">{flows.slice(0, FLOWS).map(flow => {
      const site = opened ? null : siteOf(flow.site);
      return <ItemRow key={flow.ref} leading={<Icon name={FLOW_ICON} />} title={flow.name}
        description={`${flowLine(flow)} · ${plural(flow.steps, 'passo', 'passi')}`}
        onClick={() => go(() => model.showFlow(flow.ref))}
        actions={site && <Button variant="ghost" size="xs" aria-label={`Leggi il codice di ${flow.name}`}
          onClick={() => go(() => { model.selectFlow(flow.ref); model.openCode(site.file, site.line); })}><Icon name="code" />Codice</Button>} />;
    })}</ItemList> : muted('Nessun flusso: questo run non ha regole di collegamento.')}
  </Card>;
}

function Technologies({ premap }: { premap: Premap }) {
  const { go } = useFrame();
  const all = useMemo(() => technologyRows(premap), [premap]);
  return <Cell span="full"><Card title="Tecnologie" description="Framework, librerie e servizi riconosciuti."
    end={all.length > TECHNOLOGIES && <Button variant="ghost" size="sm" onClick={() => go(() => model.selectStage('recognize_stack'))}>Tutte le {number(all.length)}</Button>}>
    {all.length > 0 ? <Grid as="ul" min="sm" gap="xs" stretch={false} aria-label="Tecnologie">{all.slice(0, TECHNOLOGIES).map(item =>
      <ItemRow key={item.key} plain leading={<Mark image={model.markUrl(item.mark)} icon="package" />} title={item.name}
        description={[categoryName(item.category), item.version].filter(Boolean).join(' · ')} />)}</Grid>
      : muted('Nessuna tecnologia riconosciuta.')}
  </Card></Cell>;
}

export function OverviewScreen() {
  const { go } = useFrame();
  const read = useModelSlice(s => s.server !== null), serverError = useModelSlice(s => s.serverError);
  const context = useModelSlice(ctx), opened = useModelSlice(isOpenedFile);
  const graph = useModelSlice(s => s.graph), error = useModelSlice(s => s.graphError);
  const plan = useModelSlice(planOf), narrow = useNarrow();
  const premap = useModelSlice(s => s.premap), premapError = useModelSlice(s => s.premapError);
  return <ScreenPanel title="Panoramica" subtitle={!narrow && context ? slug(context) : undefined}
    actions={read && context && <GraphLinks graph={error ? null : graph} />}>
    {!read ? !serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>
      : !context ? <Empty fill title="Nessun progetto" description="Seleziona una repository oppure apri un file .daodan: qui ne vedi il quadro d’insieme."
          action={<Cluster>
            <Button variant="outline" size="sm" onClick={() => go(() => model.selectStage('repository'))}>Vai al repository</Button>
            <Button variant="ghost" size="sm" onClick={() => model.openProjectDialog('open')}>Apri un file .daodan</Button>
          </Cluster>} />
      : <Column pad="lg" gap="xl">
        <Attention graph={error ? null : graph} />
        {opened && !plan && <Text as="p" variant="note">Questo file non include il piano di analisi. Per vedere la pipeline, avvia un’analisi dalla scheda Analisi.</Text>}
        {error ? <GraphFailed />
        : !graph ? <Loading label="Lettura del grafo…" />
        : !graph.nodes.length ? <NoGroups />
        : <>
          <Figures graph={graph} premap={premap} />
          <Grid min="lg" maxColumns={2} gap="lg">
            <Hubs graph={graph} />
            <Flows />
            <Relations graph={graph} />
            {premap && <CodeMap premap={premap} />}
            {premap && <Technologies premap={premap} />}
          </Grid>
          {!premap && !opened && premapError && <Note tone="warning" title="File e tecnologie non letti." announce={false}><Text pre data-selectable="">{premapError}</Text></Note>}
        </>}
      </Column>}
  </ScreenPanel>;
}
