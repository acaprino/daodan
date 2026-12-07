// The code: the files of the run as a tree, the text of the one chosen, read at the line an evidence, a symbol or a step of a flow
// names, and beside it what the run knows of the file. Nothing of the project is run: the text is read as the engine reads it.
import { useEffect, useMemo, useRef, useState } from 'react';
import { useFocusKept } from '@acaprino/imago';
import { Button, Cell, Cluster, Column, Icon, ScrollArea, Section, Text } from '@acaprino/sigrid/primitives';
import { Empty, ItemList, ItemRow } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { Tree } from '@acaprino/sigrid/assemblies';
import { CodeView } from '@acaprino/sigrid/code';
import type { CodeViewHandle } from '@acaprino/sigrid/code';
import { FLOW_ICON } from '../src/icons.ts';
import { Fold } from '../src/listed.tsx';
import { entryName } from '../src/names.ts';
import { Failed, Loading } from '../src/states.tsx';
import { number, plural } from '../src/words.ts';
import { callOutline, codeFiles, fileTree, flowPlaces, FOLDER, foldersOf, holderOf, placeAt, siteOf, symbolOutline } from './code.ts';
import type { OutlineRow } from './code.ts';
import { ScreenPanel, useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { ctx, isOpenedFile } from './snapshot.ts';
import { model, useModelSlice, useSource, useSymbols } from './use-model.ts';

const muted = (text: string) => <Text as="p" variant="muted">{text}</Text>;
const at = (file: string, line = 0) => model.keep({ codeFile: file, codeLine: line });

// The line asked for, in sight and selected: the view's own state, so no extension of the editor is the app's.
function useLine(view: React.RefObject<CodeViewHandle | null>, text: string | undefined, line: number) {
  useEffect(() => {
    const editor = view.current?.view;
    if (!editor || text === undefined || line < 1 || line > editor.state.doc.lines) return;
    const { from, to } = editor.state.doc.line(line);
    editor.dispatch({ selection: { anchor: from, head: to }, scrollIntoView: true });
  }, [text, line]);
}

function Source({ file, line }: { file: string; line: number }) {
  const found = useSource(file), view = useRef<CodeViewHandle>(null);
  useLine(view, found?.text, line);
  if (found?.error !== undefined) return <Column pad="lg"><Failed title="Sorgente non disponibile." cause={found.error} retry={() => model.retrySource(file)} /></Column>;
  if (!found || found.text === undefined) return <Column pad="lg"><Loading label="Lettura del sorgente…" /></Column>;
  // CodeView has no `fill` in the pinned Sigrid (added there, for the next release): until then the whole text is drawn and the area scrolls it.
  return <ScrollArea aria-label={`Sorgente di ${file}`}>
    <CodeView ref={view} aria-label={`Sorgente di ${file}`} value={found.text} fileName={file} docId={file} readOnly />
  </ScrollArea>;
}

// The outline of the file: its symbols and the calls written in it, each a way to its line.
const OUTLINE = 'code.outline';
function Rows({ label, rows, file, none }: { label: string; rows: OutlineRow[]; file: string; none: string }) {
  const line = useModelSlice(s => s.kept.codeLine);
  return <Section title={`${label} · ${number(rows.length)}`} level={3} icon={<Icon name={label === 'Simboli' ? 'code' : 'link'} />} gap="xs">
    {rows.length > 0 ? <ItemList aria-label={label}>{rows.map(row =>
      <ItemRow key={row.key} title={<Text pre>{row.name}</Text>} description={row.about || undefined} current={row.line > 0 && row.line === line}
        onClick={row.line > 0 ? () => at(file, row.line) : undefined} />)}</ItemList> : muted(none)}
  </Section>;
}
function Outline() {
  const file = useModelSlice(s => s.kept.codeFile);
  const found = useSymbols(file ? `file:${file}` : null);
  const graph = useModelSlice(s => s.graph), holder = holderOf(graph, file);
  const { go } = useFrame();
  if (!file) return muted('Scegli un file per vederne la struttura.');
  return <Column gap="lg">
    {found?.error !== undefined ? <Failed title="Simboli non disponibili." cause={found.error} retry={() => model.retrySymbols(`file:${file}`)} />
      : !found || found.loading ? <Loading label="Lettura dei simboli…" />
      : <>
          <Rows label="Simboli" rows={symbolOutline(found)} file={file} none="Nessun simbolo nell’outline." />
          <Rows label="Chiamate" rows={callOutline(found, file)} file={file} none="Nessuna chiamata risolta scritta in questo file." />
        </>}
    {holder && <Cluster><Button variant="outline" size="sm" onClick={() => go(() => model.showNode(holder))}><Icon name="graph" />Mostra nel grafo</Button></Cluster>}
  </Column>;
}
const outlineDetail = (file: string): Detail => ({ id: OUTLINE, key: file, title: 'Struttura', icon: 'file', name: file, content: <Outline /> });

// A flow in view is walked through the code: each step that is written somewhere, one at a time.
function Walk() {
  const flow = useModelSlice(s => (s.activeFlow && s.activeFlow.flow === s.activeFlowRef ? s.activeFlow : null));
  const name = useModelSlice(s => s.flows.find(item => item.ref === s.activeFlowRef)?.name ?? '');
  const file = useModelSlice(s => s.kept.codeFile), line = useModelSlice(s => s.kept.codeLine);
  const places = useMemo(() => flowPlaces(flow), [flow]);
  if (!flow || !places.length) return null;
  const here = placeAt(places, file, line), to = (index: number) => at(places[index].site.file, places[index].site.line);
  return <Cluster wrap={false} role="group" aria-label={`Percorso del flusso ${name}`}>
    <Icon name={FLOW_ICON} />
    <Text variant="soft" aria-live="polite">{here < 0 ? `${name} · ${plural(places.length, 'passo', 'passi')}` : `${name} · passo ${places[here].n} di ${flow.steps.length}`}</Text>
    <Button variant="ghost" size="icon-sm" aria-label="Passo precedente" disabled={here <= 0} onClick={() => to(here - 1)}><Icon name="chevronUp" /></Button>
    <Button variant="ghost" size="icon-sm" aria-label="Passo successivo" disabled={here >= places.length - 1} onClick={() => to(here < 0 ? 0 : here + 1)}><Icon name="chevronDown" /></Button>
  </Cluster>;
}

// Where to start reading, while no file is chosen: where each flow enters the code.
function Start() {
  const flows = useModelSlice(s => s.flows);
  const entries = flows.flatMap(flow => { const site = siteOf(flow.site); return site ? [{ flow, site }] : []; });
  return <Column pad="lg" gap="xl">
    <Empty title="Scegli un file" description="Il sorgente si legge qui, alla riga che un’evidenza, un simbolo o un passo di un flusso indicano." />
    {entries.length > 0 && <Section title="Punti d’ingresso dei flussi" level={3} icon={<Icon name={FLOW_ICON} />} gap="xs">
      <ItemList aria-label="Punti d’ingresso dei flussi">{entries.map(({ flow, site }) =>
        <ItemRow key={flow.ref} leading={<Icon name={FLOW_ICON} />} title={flow.name} description={`${entryName(flow.entry_kind)} · ${flow.site}`}
          onClick={() => { model.selectFlow(flow.ref); at(site.file, site.line); }} />)}</ItemList>
    </Section>}
  </Column>;
}

export const codeActions = () => null;

export function CodeScreen() {
  const { detail, show, close, asking } = useFrame();
  const context = useModelSlice(ctx), opened = useModelSlice(isOpenedFile), read = useModelSlice(s => s.server !== null), serverError = useModelSlice(s => s.serverError);
  const premap = useModelSlice(s => s.premap), graph = useModelSlice(s => s.graph);
  const file = useModelSlice(s => s.kept.codeFile), line = useModelSlice(s => s.kept.codeLine);
  const files = useMemo(() => codeFiles({ premap, graph }), [premap, graph]);
  const tree = useMemo(() => fileTree(files, mark => model.markUrl(mark)), [files]);
  const [expanded, setExpanded] = useState<string[]>(() => foldersOf(file));
  const [panes, setPanes] = useState<1 | 2>(2);
  useEffect(() => setExpanded(open => [...new Set([...open, ...foldersOf(file)])]), [file]);  // a file opened from elsewhere is in sight in the tree
  useFocusKept(panes, file);
  const outlined = detail?.id === OUTLINE && !asking;
  useEffect(() => { if (outlined && detail?.key !== file) show(outlineDetail(file)); }, [file]);  // the outline follows the file read
  const known = files.some(item => item.path === file);
  const list = <Tree aria-label="File" nodes={tree} fill={panes === 2} search searchLabel="Cerca un file" virtual={panes === 2} selected={file || null}
    expanded={expanded} onExpandedChange={setExpanded} onSelect={id => { if (!id.endsWith(FOLDER)) at(id); }} />;
  return <ScreenPanel title="Codice"
    subtitle={file ? <Text pre data-selectable="">{file}{line > 0 ? `:${line}` : ''}</Text> : context ? plural(files.length, 'file', 'file') : undefined}
    actions={<>
      <Walk />
      <Button variant="ghost" size="sm" disabled={!file} aria-pressed={outlined} onClick={() => (outlined ? close() : show(outlineDetail(file)))}>
        <Icon name="structure" />Struttura</Button>
    </>}>
    {!read ? !serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>
      : !context ? <Empty fill title="Nessun codice" description="Seleziona una repository: il suo sorgente si legge qui, senza eseguirlo."
          action={<Button variant="outline" size="sm" onClick={() => model.selectStage('repository')}>Vai al repository</Button>} />
      : opened ? <Empty fill title="Sorgente non disponibile" description="Un file .daodan aperto da solo non porta il sorgente: serve una repository analizzata." />
      : <Cell grow>
          <SplitPane start={list} startLabel="File" endLabel="Sorgente" label="Ridimensiona: file" defaultSize={280} minStart={200} minEnd={360}
            show="end" storageKey="daodan.split.code" onPanesChange={setPanes}>
            <Column fill>
              {panes === 1 && <Column pad="sm"><Fold label={`File · ${number(files.length)}`}>{list}</Fold></Column>}
              {!file ? <Start /> : !known && files.length > 0 && premap ? <Column pad="lg"><Empty title="File non in questo run" description={file} action={<Button variant="outline" size="sm" onClick={() => at('')}>Scegli un altro file</Button>} /></Column>
                : <Source file={file} line={line} />}
            </Column>
          </SplitPane>
        </Cell>}
  </ScreenPanel>;
}
