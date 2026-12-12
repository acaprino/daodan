// The overview: the run at a glance, before any of it is read closely. How much there is, how sure the relations are, where the code
// is, and the ways in: the groups the most relations go through, the flows, the files.
import { useMemo } from 'react';
import { useMedia } from '@acaprino/sigrid';
import { Badge, Button, Card, Cluster, Column, Grid, Icon, Text } from '@acaprino/sigrid/primitives';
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
import { complete, ctx, isOpenedFile, slug } from './snapshot.ts';
import type { Premap } from './snapshot.ts';
import { GraphFailed, NoGroups } from './states.tsx';
import { model, useModelSlice } from './use-model.ts';

export const overviewActions = () => null;

const FLOWS = 6, TECHNOLOGIES = 8;
const muted = (text: string) => <Text as="p" variant="muted">{text}</Text>;

// The plan can be inspected before the code graph exists. A saved graph may have no plan.
function GraphLinks({ graph }: { graph: Graph | null }) {
  const { go, show } = useFrame();
  const plan = useModelSlice(planOf), gaps = useModelSlice(s => gapRows(s).length);
  const done = useModelSlice(complete), opened = useModelSlice(isOpenedFile);
  const uncertain = graph?.edges.filter(isUncertain).length ?? 0;
  return <Column gap="sm">
    <Cluster>
      {!!graph?.nodes.length && <Button onClick={() => go(model.showFullGraph)}><Icon name="graph" />Grafo del codice</Button>}
      {plan ? <Button variant="outline" onClick={() => go(() => model.setPlanGraph(true))}><Icon name="structure" />Grafo del piano</Button>
        : !done && !opened && <Button variant="outline" onClick={() => go(() => model.navigate('analysis'))}>Vai all’analisi</Button>}
      {gaps > 0 && <Button variant="outline" onClick={() => show({ id: 'overview.gaps', title: 'Che cosa manca', icon: 'alert', name: <RunName />, content: <Gaps /> })}>
        <Icon name="alert" />{plural(gaps, 'informazione mancante', 'informazioni mancanti')}</Button>}
      {uncertain > 0 && <Badge tone="warning">{plural(uncertain, 'relazione incerta', 'relazioni incerte')}</Badge>}
    </Cluster>
    {opened && !plan && <Text as="p" variant="note">Questo file non include il piano di analisi. Per vedere la pipeline, avvia un’analisi dalla scheda Analisi.</Text>}
  </Column>;
}

function Figures({ graph, premap }: { graph: Graph; premap: Premap | null }) {
  const flows = useModelSlice(s => s.flows.length);
  const narrow = useMedia('(width < 620px)');
  const external = graph.nodes.filter(node => node.location === 'external').length;
  const figures: [string, number][] = [
    ['File analizzati', graph.files], ['Nodi interni', graph.nodes.length - external], ['Nodi esterni', external],
    ['Relazioni', graph.edges.length], ['Flussi', flows],
  ];
  if (premap) figures.push(['Linguaggi', premap.languages.length]);
  return narrow ? <DescriptionList aria-label="Cifre del run" values="end" items={figures.map(([name, value]) => ({ name, value: number(value) }))} />
    : <Grid min="sm" gap="md">{figures.map(([name, value]) => <Metric key={name} variant="plain" label={name} value={number(value)} />)}</Grid>;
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
    <Card title="Dove sta il codice" description="Ogni file pesa quanto le sue righe. Premi un file per leggerlo.">
      {files.length > 0 ? <FileMap aria-label="Mappa del codice" files={files} height={260} formatValue={value => plural(value, 'riga', 'righe')}
        onSelect={path => go(() => model.openCode(path))} /> : muted('Nessun file con righe contate.')}
    </Card>
    <Card title="Linguaggi" description="Righe di codice per linguaggio.">
      {languages.length > 0 ? <BarChart aria-label="Righe per linguaggio" data={languages} xKey="language" horizontal height={Math.max(160, languages.length * 32 + 48)}
        series={[{ key: 'righe', label: 'Righe' }]} formatValue={value => number(value)} /> : muted('Nessun linguaggio riconosciuto.')}
    </Card>
  </>;
}

function Hubs({ graph }: { graph: Graph }) {
  const { go } = useFrame();
  const rows = useMemo(() => hubs(graph), [graph]);
  return <Card title="Snodi" description="I nodi con più collegamenti">
    {rows.length > 0 ? <ItemList aria-label="Snodi">{rows.map(hub =>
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
      : flows.length > 0 ? <ItemList aria-label="Flussi">{flows.slice(0, FLOWS).map(flow => {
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
  return <Card title="Tecnologie" description="Framework, librerie e servizi riconosciuti."
    end={all.length > TECHNOLOGIES && <Button variant="ghost" size="sm" onClick={() => go(() => model.selectStage('recognize_stack'))}>Tutte le {number(all.length)}</Button>}>
    {all.length > 0 ? <ItemList aria-label="Tecnologie">{all.slice(0, TECHNOLOGIES).map(item =>
      <ItemRow key={item.key} plain leading={<Mark image={model.markUrl(item.mark)} icon="package" />} title={item.name}
        description={[categoryName(item.category), item.version].filter(Boolean).join(' · ')} />)}</ItemList>
      : muted('Nessuna tecnologia riconosciuta.')}
  </Card>;
}

export function OverviewScreen() {
  const { go } = useFrame();
  const read = useModelSlice(s => s.server !== null), serverError = useModelSlice(s => s.serverError);
  const context = useModelSlice(ctx), opened = useModelSlice(isOpenedFile);
  const graph = useModelSlice(s => s.graph), error = useModelSlice(s => s.graphError);
  const premap = useModelSlice(s => s.premap), premapError = useModelSlice(s => s.premapError);
  return <ScreenPanel title="Panoramica" subtitle={context ? slug(context) : undefined}>
    {!read ? !serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>
      : !context ? <Empty fill title="Nessun progetto" description="Seleziona una repository oppure apri un file .daodan: qui ne vedi il quadro d’insieme."
          action={<Cluster>
            <Button variant="outline" size="sm" onClick={() => go(() => model.selectStage('repository'))}>Vai al repository</Button>
            <Button variant="ghost" size="sm" onClick={() => model.openProjectDialog('open')}>Apri un file .daodan</Button>
          </Cluster>} />
      : <Column pad="lg" gap="lg">
        <GraphLinks graph={error ? null : graph} />
        {error ? <GraphFailed />
        : !graph ? <Loading label="Lettura del grafo…" />
        : !graph.nodes.length ? <NoGroups />
        : <>
          <Figures graph={graph} premap={premap} />
          <Grid min="lg" gap="lg">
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
