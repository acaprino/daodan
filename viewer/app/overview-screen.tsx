// The overview: the run at a glance, before any of it is read closely. How much there is, how sure the relations are, where the code
// is, and the ways in: the groups the most relations go through, the flows, the files. Every figure leads to the screen that shows it.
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
import { graphVerdict, levelLabel } from './graph.ts';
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

// The figures of the run. The first is the one the screen is about; each of the others is a way to where it is shown.
function Figures({ graph, premap }: { graph: Graph; premap: Premap | null }) {
  const { go } = useFrame();
  const flows = useModelSlice(s => s.flows.length), gaps = graph.gaps?.length ?? 0;
  const done = useModelSlice(complete);
  const verdict = graphVerdict(graph, gaps), narrow = useMedia('(width < 620px)');  // a phone reads the figures as lines, not as a pile of cards
  const figures: [string, number, string?][] = [
    [levelLabel(graph), graph.nodes.length, graph.unassigned.count > 0 ? `${plural(graph.unassigned.count, 'file', 'file')} fuori dai gruppi` : undefined],
    ['Relazioni', graph.edges.length], ['Flussi', flows], ...(premap ? [['Linguaggi', premap.languages.length] as [string, number]] : []), ['Informazioni mancanti', gaps],
  ];
  return <Column gap="lg">
    <Cluster align="end" gap="xl">
      <Metric variant="plain" size="lg" label="File analizzati" value={number(graph.files)} />
      <Column gap="sm">
        <Text as="p" variant="soft">{verdict.title}</Text>
        <Cluster>
          <Button onClick={() => go(() => model.showFullGraph())}><Icon name="graph" />Apri il grafo</Button>
          {!done && <Button variant="outline" onClick={() => go(() => model.navigate('analysis'))}><Icon name="layers" />Vai all’analisi</Button>}
        </Cluster>
      </Column>
    </Cluster>
    {narrow ? <DescriptionList aria-label="Cifre del run" values="end" items={figures.map(([name, value]) => ({ name, value: number(value) }))} />
      : <Grid min="sm" gap="md">{figures.map(([name, value, caption]) => <Metric key={name} label={name} value={number(value)} caption={caption} />)}</Grid>}
  </Column>;
}

function Relations({ graph }: { graph: Graph }) {
  const proof = useMemo(() => proofShares(graph), [graph]), kinds = useMemo(() => kindShares(graph), [graph]);
  return <Card title="Relazioni" description="Che cosa le prova, e che cosa fanno.">
    {proof.length > 0 ? <PieChart aria-label="Relazioni per prova" data={proof} centerValue={number(graph.edges.length)} centerLabel="relazioni" height={220}
      formatValue={value => plural(value, 'relazione', 'relazioni')} /> : muted('Nessuna relazione tra i gruppi.')}
    {kinds.length > 0 && <Cluster>{kinds.map(kind => <Badge key={kind.name} variant="secondary">{kind.name} · {number(kind.value)}</Badge>)}</Cluster>}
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
  return <Card title="Snodi" description="I gruppi da cui passano più relazioni: da qui si legge il sistema.">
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
  return <Card title="Flussi" description="Che cosa succede da un punto d’ingresso in poi."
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
      : error ? <Column pad="lg"><GraphFailed /></Column>
      : !graph ? <Column pad="lg"><Loading label="Lettura del grafo…" /></Column>
      : !graph.nodes.length ? <NoGroups fill />
      : <Column pad="lg" gap="xl">
          <Figures graph={graph} premap={premap} />
          <Grid min="lg" gap="lg">
            <Relations graph={graph} />
            <Hubs graph={graph} />
            <Flows />
            {premap && <CodeMap premap={premap} />}
            {premap && <Technologies premap={premap} />}
          </Grid>
          {!premap && !opened && premapError && <Note tone="warning" title="File e tecnologie non letti." announce={false}><Text pre data-selectable="">{premapError}</Text></Note>}
        </Column>}
  </ScreenPanel>;
}
