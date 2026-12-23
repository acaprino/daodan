// The code: at the start the files of the run as a tree, what changed since another commit, or the problems found; beside the list the
// text of the file chosen, read at the line an evidence, a symbol, a step of a flow or a problem names, or its change. Nothing of the project is run: the text is read as the engine reads it.
import { useEffect, useMemo, useRef, useState } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { Button, Cell, Cluster, Column, Icon, Section, Text, ToggleGroup, ToggleGroupItem } from '@acaprino/sigrid/primitives';
import { Empty, ItemList, ItemRow } from '@acaprino/sigrid/components';
import { SplitPane } from '@acaprino/sigrid/layout';
import { Tree } from '@acaprino/sigrid/assemblies';
import { CodeView } from '@acaprino/sigrid/code';
import type { CodeViewHandle } from '@acaprino/sigrid/code';
import type { EditorView } from '@codemirror/view';  // its type only: the view is the toolkit's, reached through the handle
import { FLOW_ICON } from '../src/icons.ts';
import { useTight } from './work.tsx';
import { Fold } from '../src/listed.tsx';
import { flowLine } from '../src/names.ts';
import { Failed, Loading } from '../src/states.tsx';
import { number, plural } from '../src/words.ts';
import { callOutline, canRead, codeFiles, fileState, fileTree, flowPlaces, FOLDER, foldersOf, holderOf, placeAt, siteOf, symbolOutline } from './code.ts';
import type { OutlineRow } from './code.ts';
import { ChangesList, ChangeView, useComparison } from './code-changes.tsx';
import { problemDetail, PROBLEM, ProblemsList, useProblems } from './code-problems.tsx';
import { ScreenPanel, useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import { ctx, isOpenedFile } from './snapshot.ts';
import type { CodeMode } from './storage.ts';
import { model, useModelSlice, useSource, useSymbols } from './use-model.ts';

const muted = (text: string) => <Text as="p" variant="muted">{text}</Text>;
const at = (file: string, line = 0) => model.readAt(file, line);

// The line asked for, selected and in the middle of the view, each time it is asked (the same line asked again comes back in sight):
// the view's own state, so no extension of the editor is the app's.
function useLine(view: React.RefObject<CodeViewHandle | null>, text: string | undefined, line: number) {
  const asked = useModelSlice(s => s.codeAsked);
  useEffect(() => {
    const editor = view.current?.view;
    if (!editor || text === undefined || line < 1) return;
    const { from, to } = editor.state.doc.line(Math.min(line, editor.state.doc.lines));  // past the end: its last line
    const View = editor.constructor as typeof EditorView;
    editor.dispatch({ selection: { anchor: from, head: to }, effects: View.scrollIntoView(from, { y: 'center' }) });
  }, [text, line, asked]);
}

function Source({ file, line }: { file: string; line: number }) {
  const found = useSource(file), view = useRef<CodeViewHandle>(null);
  useLine(view, found?.text, line);
  if (found?.error !== undefined) return <Column pad="lg"><Failed title="Sorgente non disponibile." cause={found.error} retry={() => model.retrySource(file)} /></Column>;
  if (!found || found.text === undefined) return <Column pad="lg"><Loading label="Lettura del sorgente…" /></Column>;
  // As tall as the pane: the view scrolls its own text, so its search and its long lines stay in sight at any line.
  return <CodeView ref={view} fill aria-label={`Sorgente di ${file}`} value={found.text} fileName={file} docId={file} readOnly />;
}

// The outline of the file: its symbols and the calls written in it, each a way to its line.
const OUTLINE = 'code.outline';
function Rows({ label, rows, file, none }: { label: string; rows: OutlineRow[]; file: string; none: string }) {
  const line = useModelSlice(s => s.kept.codeLine), tight = useTight();
  const { close } = useFrame();
  return <Section title={`${label} · ${number(rows.length)}`} level={3} icon={<Icon name={label === 'Simboli' ? 'code' : 'link'} />} gap="xs">
    {rows.length > 0 ? <ItemList aria-label={label}>{rows.map(row =>
      <ItemRow key={row.key} title={<Text pre>{row.name}</Text>} description={row.about || undefined} current={row.line > 0 && row.line === line}
        onClick={row.line > 0 ? () => { at(file, row.line); if (tight) close(); } : undefined} />)}</ItemList> : muted(none)}
  </Section>;
}
function Outline() {
  const file = useModelSlice(s => s.kept.codeFile);
  const found = useSymbols(file ? `file:${file}` : null);
  const graph = useModelSlice(s => s.graph), holder = holderOf(graph, file);
  const { go, show } = useFrame();
  const problems = useProblems().filter(item => item.file === file);
  if (!file) return muted('Scegli un file per vederne la struttura.');
  return <Column gap="lg">
    {problems.length > 0 && <Section title={`Problemi · ${number(problems.length)}`} level={3} icon={<Icon name="alert" />} gap="xs">
      <ItemList aria-label="Problemi del file">{problems.map(item => <ItemRow key={item.key} title={item.title} wrapTitle description={item.line > 0 ? `riga ${item.line}` : undefined}
        onClick={() => { model.showProblem(item.key, item.file, item.line); show(problemDetail(item)); }} />)}</ItemList>
    </Section>}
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
  const premap = useModelSlice(s => s.premap);
  const places = useMemo(() => flowPlaces(flow).filter(place => canRead({ premap }, place.site.file)), [flow, premap]);
  // The step read now is the walk's own: two steps at one place, or a path that comes back to a place, are still told apart. A place
  // chosen elsewhere (the tree, the outline) is found on the path again, at its first step there.
  const [step, setStep] = useState(-1);
  if (!flow || !places.length) return null;
  const same = (index: number) => places[index]?.site.file === file && places[index]?.site.line === line;
  const here = same(step) ? step : placeAt(places, file, line);
  const to = (index: number) => { setStep(index); at(places[index].site.file, places[index].site.line); };
  return <Cluster wrap={false} role="group" aria-label={`Percorso del flusso ${name}`}>
    <Icon name={FLOW_ICON} />
    <Text variant="soft" aria-live="polite">{here < 0 ? `${name} · ${plural(places.length, 'passo', 'passi')}` : `${name} · passo ${places[here].n} di ${flow.steps.length}`}</Text>
    <Button variant="ghost" size="icon-sm" aria-label="Passo precedente" disabled={here <= 0} onClick={() => to(here - 1)}><Icon name="chevronUp" /></Button>
    <Button variant="ghost" size="icon-sm" aria-label="Passo successivo" disabled={here >= places.length - 1} onClick={() => to(here < 0 ? 0 : here + 1)}><Icon name="chevronDown" /></Button>
    <Button variant="ghost" size="icon-sm" aria-label="Lascia il flusso" onClick={() => model.selectFlow(null)}><Icon name="close" /></Button>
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
        <ItemRow key={flow.ref} leading={<Icon name={FLOW_ICON} />} title={flow.name} description={`${flowLine(flow)} · ${flow.site}`}
          onClick={() => { model.selectFlow(flow.ref); at(site.file, site.line); }} />)}</ItemList>
    </Section>}
  </Column>;
}

export const codeActions = () => null;

const MODES: readonly { mode: CodeMode; label: string }[] = [{ mode: 'files', label: 'File' }, { mode: 'changes', label: 'Modifiche' }, { mode: 'problems', label: 'Problemi' }];

export function CodeScreen() {
  const { detail, show, close, asking, go } = useFrame();
  const context = useModelSlice(ctx), opened = useModelSlice(isOpenedFile), read = useModelSlice(s => s.server !== null), serverError = useModelSlice(s => s.serverError);
  const premap = useModelSlice(s => s.premap), graph = useModelSlice(s => s.graph);
  const file = useModelSlice(s => s.kept.codeFile), line = useModelSlice(s => s.kept.codeLine);
  const files = useMemo(() => codeFiles({ premap, graph }), [premap, graph]);
  const tree = useMemo(() => fileTree(files, mark => model.markUrl(mark)), [files]);
  const mode = useModelSlice(s => s.kept.codeMode), problems = useProblems(), problem = useModelSlice(s => s.problem), comparison = useComparison();
  const [expanded, setExpanded] = useState<string[]>(() => foldersOf(file));
  const [panes, setPanes] = useState<1 | 2>(2);
  useEffect(() => setExpanded(open => [...new Set([...open, ...foldersOf(file)])]), [file]);  // a file opened from elsewhere is in sight in the tree
  useFocusKept(panes, file, mode, problem);
  const outlined = detail?.id === OUTLINE && !asking;
  useEffect(() => { if (outlined && detail?.key !== file) show(outlineDetail(file)); }, [file]);  // the outline follows the file read
  const state = fileState({ premap }, file), reading = Boolean(context) && !opened;  // a place kept from another run is not shown
  const fileList = <Tree aria-label="File" nodes={tree} fill={panes === 2} search searchLabel="Cerca un file" virtual={panes === 2} selected={file || null}
    expanded={expanded} onExpandedChange={setExpanded} onSelect={id => { if (!id.endsWith(FOLDER)) at(id); }} />;
  const lists: Record<CodeMode, { name: string; list: React.ReactNode }> = {
    files: { name: `File · ${number(files.length)}`, list: fileList },
    changes: { name: 'File modificati', list: <ChangesList /> },
    problems: { name: `Problemi · ${number(problems.length)}`, list: <ProblemsList /> },
  };
  const { name, list } = lists[mode];
  const pick = (next: CodeMode) => { if (detail?.id === (next === 'problems' ? OUTLINE : PROBLEM) && !asking) close(); model.showCode(next); };
  return <ScreenPanel title="Codice"
    subtitle={mode === 'changes' && reading ? comparison : file && reading ? <Text pre data-selectable="">{file}{line > 0 ? `:${line}` : ''}</Text> : reading ? plural(files.length, 'file', 'file') : undefined}
    actions={<>
      {mode === 'files' && <Walk />}
      <Button variant="ghost" size="sm" disabled={!file || !reading || mode === 'changes'} aria-pressed={outlined} onClick={() => (outlined ? close() : show(outlineDetail(file)))}>
        <Icon name="structure" />Struttura</Button>
      <ToggleGroup aria-label="Che cosa elenca" value={mode} onValueChange={next => pick(next as CodeMode)}>
        {MODES.map(item => <ToggleGroupItem key={item.mode} value={item.mode} disabled={!reading}>{item.label}</ToggleGroupItem>)}
      </ToggleGroup>
    </>}>
    {!read ? !serverError && <Column pad="lg"><Loading label="Lettura dello stato del server…" /></Column>
      : !context ? <Empty fill title="Nessun codice" description="Seleziona una repository: il suo sorgente si legge qui, senza eseguirlo."
          action={<Button variant="outline" size="sm" onClick={() => model.selectStage('repository')}>Vai al repository</Button>} />
      : opened ? <Empty fill title="Sorgente non disponibile" description="Un file .daodan aperto da solo non porta il sorgente: serve una repository analizzata."
          action={<Button variant="outline" size="sm" onClick={() => go(() => model.navigate('graph'))}>Apri il grafo</Button>} />
      : <Cell grow>
          <SplitPane start={list} startLabel={name} endLabel={mode === 'changes' ? 'Modifica' : 'Sorgente'} label="Ridimensiona: elenco" defaultSize={300} minStart={200} minEnd={360}
            show="end" storageKey="daodan.split.code" onPanesChange={setPanes}>
            <Column fill>
              {panes === 1 && <Column pad="sm"><Fold key={`${mode} ${problem}`} label={name} start={mode === 'problems' && !problem}>{list}</Fold></Column>}
              {mode === 'changes' ? <ChangeView />
                : !file ? mode === 'files' ? <Start /> : <Empty fill title={problems.length ? 'Scegli un problema' : 'Nessun file da leggere'}
                    description={problems.length ? 'Il sorgente si apre alla sua riga; quelli senza un file si leggono nel dettaglio.' : 'Quando un problema indica un file, il sorgente si apre qui.'} /> : state.kind === 'excluded' || state.kind === 'absent'
                ? <Column pad="lg"><Empty title={state.kind === 'excluded' ? 'File escluso dalla lettura' : 'File non in questo run'}
                    description={state.kind === 'excluded' ? `${file} · ${state.why}` : file}
                    action={<Button variant="outline" size="sm" onClick={() => at('')}>Scegli un altro file</Button>} /></Column>
                : <Source file={file} line={line} />}
            </Column>
          </SplitPane>
        </Cell>}
  </ScreenPanel>;
}
