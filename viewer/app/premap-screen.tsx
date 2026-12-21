// What the first steps found in the repository, before its behaviour is read, each on the page of its step: the files, the technologies,
// and the modules with what each depends on. What is pressed, and where all this comes from, are in the details.
import { useMemo } from 'react';
import type { ComponentType } from 'react';
import { Badge, Button, Card, Cell, Cluster, Column, Grid, Icon, Logo, Section, Text, ToggleGroup, ToggleGroupItem } from '@acaprino/sigrid/primitives';
import { DescriptionList, Empty } from '@acaprino/sigrid/components';
import { Tree } from '@acaprino/sigrid/assemblies';
import { FileMap, Treemap } from '@acaprino/sigrid/chart';
import { DataTable } from '@acaprino/sigrid/table';
import type { DataColumn } from '@acaprino/sigrid/table';
import { List, Listed } from '../src/listed.tsx';
import { Mark } from '../src/mark.tsx';
import { Failed, Loading } from '../src/states.tsx';
import { MORE, number, plural } from '../src/words.ts';
import { ALL } from './facet.ts';
import { useFrame } from './frame.tsx';
import type { Detail } from './frame.tsx';
import {
  categoryFacet, categoryName, dependenciesIn, dependencyFacts, dependencyRows, fileMapFiles, fileRows, filesIn, keptBranches, languageFacet, moduleFacet,
  nameOf, openBranches, PROVENANCE_NOTES, provenanceFacts, READ_STATE, readFacet, readIn, readOrder, readRows, scopeFacet,
  stateFacet, stateName, technologiesIn, technologyModules, technologyRows, technologyTreemap, unitFacts, unitOf, unitTree, usedIn,
} from './premap.ts';
import type { DependencyRow, FileRow, ReadRow, ReadState, TechnologyRow } from './premap.ts';
import { RunName } from './provenance.tsx';
import { ctx } from './snapshot.ts';
import type { Premap, Unit } from './snapshot.ts';
import { model, useModel } from './use-model.ts';
import { Board, Facet, Rest, Search, useChosen, useColumns, useTight } from './work.tsx';

type Shown = { premap: Premap };
const NONE_FOUND = 'Cambia la ricerca o i filtri.';

// -- the files ---------------------------------------------------------------------------------------------------------

const fileIcon = (path: string): 'folder' | 'file' => (path.endsWith('/') ? 'folder' : 'file');
const pathCell = (path: string, mark?: string) => <Cluster wrap={false}><Mark image={model.markUrl(mark)} icon={fileIcon(path)} /><Cell grow><Text truncate>{path}</Text></Cell></Cluster>;
const FILE_COLUMNS: readonly DataColumn<FileRow>[] = [
  { id: 'path', header: 'File', grow: true, sortValue: row => row.path.toLowerCase(), cell: row => pathCell(row.path, row.mark) },
  { id: 'language', header: 'Linguaggio', sortValue: row => row.language, cell: row => <Text variant="soft">{row.language || '—'}</Text> },
  { id: 'lines', header: 'Righe', align: 'end', sortValue: row => row.lines ?? -1, cell: row => (row.lines === null ? '—' : number(row.lines)) },
  { id: 'state', header: 'Esito', sortValue: row => stateName(row),
    cell: row => <Badge variant="secondary" tone={row.out ? 'warning' : row.state === 'code' ? 'success' : undefined}>{stateName(row)}</Badge> },
];
const FILES = { query: '', state: ALL, language: ALL };

const fileDetail = (row: FileRow): Detail => ({
  id: 'premap.file', key: row.path, title: 'File', icon: fileIcon(row.path), image: model.markUrl(row.mark), name: nameOf(row.path),
  content: <DescriptionList items={[
    { name: 'Percorso', value: row.path, code: true }, { name: 'Esito', value: row.out ? `Escluso: ${stateName(row).toLowerCase()}` : stateName(row) },
    { name: 'Linguaggio', value: row.language || 'Nessuno' }, row.lines !== null && { name: 'Righe', value: number(row.lines) }, { name: 'Modulo', value: row.module },
  ]} />,
});

function Files({ premap }: Shown) {
  const { search, field, show, detail } = useFrame();
  const tight = useTight();
  const [chosen, choose] = useChosen('list_files', FILES);
  const all = useMemo(() => fileRows(premap), [premap]), states = useMemo(() => stateFacet(all), [all]), languages = useMemo(() => languageFacet(all), [all]);
  const rows = useMemo(() => filesIn(all, chosen), [all, chosen.query, chosen.state, chosen.language]);
  const mapFiles = useMemo(() => fileMapFiles(rows), [rows]);
  const selected = detail?.id === 'premap.file' ? (detail.key ?? null) : null;
  const open = (row: FileRow) => show(fileDetail(row));
  const selectPath = (path: string) => {
    const found = rows.find(row => row.path === path) ?? all.find(row => row.path === path);
    if (found) open(found);
  };
  return (
    <Board name="files" startLabel="Filtri" endLabel="File" size={280} start={<>
      <Facet title="Esito" icon="filter" value={chosen.state} rows={states} onChange={state => choose({ state })} />
      <Facet title="Linguaggio" icon="code" value={chosen.language} rows={languages} onChange={language => choose({ language })} />
    </>}>
      <Search field={search} label="Cerca un file" value={chosen.query} onChange={query => choose({ query })} said={plural(rows.length, 'file', 'file')}
        on={chosen.query !== '' || chosen.state !== ALL || chosen.language !== ALL} onClear={() => { choose(FILES); field?.focus(); }} />
      {mapFiles.length > 0 && <FileMap aria-label="Mappa dei file" files={mapFiles} selected={selected} onSelect={selectPath}
        formatValue={value => plural(value, 'riga', 'righe')} height={176} />}
      <Cell grow><DataTable aria-label="File del progetto" columns={useColumns(FILE_COLUMNS, ['path', 'state'])} rows={rows} rowId={row => row.path} fill virtual={!tight}
        current={selected} empty={<Empty title="Nessun file trovato" description={NONE_FOUND} />} onRowPress={open} /></Cell>
    </Board>
  );
}

// -- the reading -------------------------------------------------------------------------------------------------------

const READ_TONE: Record<ReadState, 'success' | 'warning' | 'danger'> = { read: 'success', blind: 'warning', unread: 'danger' };
const READ_COLUMNS: readonly DataColumn<ReadRow>[] = [
  { id: 'path', header: 'File', grow: true, sortValue: row => row.path.toLowerCase(), cell: row => pathCell(row.path, row.mark) },
  { id: 'language', header: 'Linguaggio', sortValue: row => row.language, cell: row => <Text variant="soft">{row.language}</Text> },
  { id: 'module', header: 'Modulo', sortValue: row => row.module, cell: row => <Text variant="soft">{row.module}</Text> },
  { id: 'symbols', header: 'Funzioni e classi', align: 'end', sortValue: row => row.symbols, cell: row => number(row.symbols) },
  { id: 'state', header: 'Esito', sortValue: row => readOrder(row.state), cell: row => <Badge variant="secondary" tone={READ_TONE[row.state]}>{READ_STATE[row.state]}</Badge> },
];
const READING = { query: '', state: ALL, module: ALL };

function Reading({ premap }: Shown) {
  const { search, field, show, detail } = useFrame();
  const tight = useTight();
  const [chosen, choose] = useChosen('read_code', READING);
  const all = useMemo(() => readRows(premap), [premap]), states = useMemo(() => readFacet(all), [all]), modules = useMemo(() => moduleFacet(all), [all]);
  const rows = useMemo(() => readIn(all, chosen), [all, chosen.query, chosen.state, chosen.module]);
  return (
    <Board name="reading" startLabel="Filtri" endLabel="File letti" size={280} start={<>
      <Facet title="Esito" icon="filter" value={chosen.state} rows={states} onChange={state => choose({ state })} />
      <Facet title="Modulo" icon="package" value={chosen.module} rows={modules} onChange={module => choose({ module })} />
    </>}>
      <Search field={search} label="Cerca un file letto" value={chosen.query} onChange={query => choose({ query })} said={plural(rows.length, 'file', 'file')}
        on={chosen.query !== '' || chosen.state !== ALL || chosen.module !== ALL} onClear={() => { choose(READING); field?.focus(); }} />
      <Cell grow><DataTable aria-label="File letti" columns={useColumns(READ_COLUMNS, ['path', 'state'])} rows={rows} rowId={row => row.path} fill virtual={!tight} defaultSort={{ column: 'state', descending: false }}
        current={detail?.id === 'premap.read' ? detail.key : null} empty={<Empty title="Nessun file trovato" description={NONE_FOUND} />}
        onRowPress={row => show({ id: 'premap.read', key: row.path, title: 'File letto', icon: 'file', image: model.markUrl(row.mark), name: nameOf(row.path), content: <DescriptionList items={[
          { name: 'Percorso', value: row.path, code: true }, { name: 'Esito', value: READ_STATE[row.state] }, { name: 'Linguaggio', value: row.language },
          { name: 'Modulo', value: row.module }, { name: 'Funzioni e classi', value: number(row.symbols) }, { name: 'Import', value: number(row.imports) }]} /> })} /></Cell>
    </Board>
  );
}

// -- the technologies --------------------------------------------------------------------------------------------------

const VERSION_UNKNOWN = 'Non trovata';
const TECHNOLOGY_COLUMNS: readonly DataColumn<TechnologyRow>[] = [
  { id: 'name', header: 'Tecnologia', grow: true, sortValue: row => row.name.toLowerCase(),
    cell: row => <Cluster wrap={false}><Mark image={model.markUrl(row.mark)} icon="labels" /><Cell grow><Text variant="strong" truncate>{row.name}</Text></Cell></Cluster> },
  { id: 'category', header: 'Categoria', sortValue: row => row.category, cell: row => <Text variant="soft">{categoryName(row.category)}</Text> },
  { id: 'version', header: 'Versione', sortValue: row => row.version, cell: row => row.version || <Text variant="note">—</Text> },
  { id: 'used', header: 'Usata in', align: 'end', sortValue: row => row.modules.length, cell: row => (row.modules.length ? plural(row.modules.length, 'modulo', 'moduli') : '—') },
];
const TECHNOLOGIES = { query: '', category: ALL, module: ALL };
const TECHNOLOGY = 'premap.technology';

const technologyDetail = (row: TechnologyRow): Detail => ({ id: TECHNOLOGY, key: row.key, title: 'Tecnologia', icon: 'labels', image: model.markUrl(row.mark), name: row.name,
  content: <Column gap="lg">
    <DescriptionList items={[{ name: 'Categoria', value: categoryName(row.category) }, { name: 'Versione', value: row.version || VERSION_UNKNOWN },
      { name: 'Usata in', value: row.modules.join(', ') || 'Nel progetto' }]} />
    <Section title="Dove compare" level={3} icon={<Icon name="file" />}>
      <Listed label="Dove compare" first={12} more={MORE.evidence} items={row.places.map(place =>
        <><Text mono>{place.source || '—'}</Text>{place.module && <Text variant="note">{place.module}</Text>}</>)} />
    </Section>
  </Column> });

// A logo with no picture is its icon, in the same box.
function TechnologyCard({ row, current, onOpen }: { row: TechnologyRow; current: boolean; onOpen: () => void }) {
  const mark = model.markUrl(row.mark);
  return <Card as="article" aria-label={row.name}>
    <Cluster wrap={false} align="start" gap="md">
      {mark ? <Logo src={mark} icon="labels" size="lg" decorative /> : <Icon name="labels" />}
      <Cell grow><Column gap="xs">
        <Cluster><Button variant="link" size="inline" aria-pressed={current || undefined} onClick={onOpen}>{row.name}</Button></Cluster>
        <Text variant="note">{row.version ? `Versione ${row.version}` : 'Versione non trovata'}</Text>
        <Text variant="note">{usedIn(row)}</Text>
      </Column></Cell>
    </Cluster>
  </Card>;
}

function Technologies({ premap }: Shown) {
  const s = useModel();
  const { search, field, show, detail } = useFrame();
  const [chosen, choose] = useChosen('recognize_stack', TECHNOLOGIES);
  const all = useMemo(() => technologyRows(premap), [premap]);
  const categories = useMemo(() => categoryFacet(all), [all]), modules = useMemo(() => technologyModules(all), [all]);
  const columns = useColumns(TECHNOLOGY_COLUMNS, ['name', 'version']);
  const rows = useMemo(() => technologiesIn(all, chosen), [all, chosen.query, chosen.category, chosen.module]);
  const layout = s.kept.technologyLayout, current = detail?.id === TECHNOLOGY ? detail.key : undefined;
  const treemap = useMemo(() => technologyTreemap(rows), [rows]);
  const empty = <Empty title={all.length ? 'Nessuna tecnologia trovata' : 'Nessuna tecnologia riconosciuta'} description={all.length ? NONE_FOUND : undefined} />;
  const open = (row: TechnologyRow) => show(technologyDetail(row));
  const selectTech = (key: string) => {
    const found = rows.find(row => row.key === key) ?? all.find(row => row.key === key);
    if (found) open(found);
  };
  return (
    <Board name="technologies" startLabel="Filtri" endLabel="Tecnologie" size={280} start={<>
      <Facet title="Categoria" icon="tag" value={chosen.category} rows={categories} onChange={category => choose({ category })} />
      <Facet title="Modulo" icon="package" value={chosen.module} rows={modules} onChange={module => choose({ module })} />
    </>}>
      <Search field={search} label="Cerca una tecnologia" value={chosen.query} onChange={query => choose({ query })}
        said={plural(rows.length, 'tecnologia', 'tecnologie')} on={chosen.query !== '' || chosen.category !== ALL || chosen.module !== ALL}
        onClear={() => { choose(TECHNOLOGIES); field?.focus(); }}>
        <ToggleGroup aria-label="Come si vedono" value={layout} onValueChange={technologyLayout => model.keep({ technologyLayout })}>
          <ToggleGroupItem value="grid"><Icon name="layout" />Griglia</ToggleGroupItem>
          <ToggleGroupItem value="list"><Icon name="bulletList" />Elenco</ToggleGroupItem>
        </ToggleGroup>
      </Search>
      {treemap.items.length > 0 && <Treemap aria-label="Peso delle tecnologie" items={treemap.items} selected={current ?? null} onSelect={selectTech}
        formatValue={value => plural(value, treemap.unit[0], treemap.unit[1])} height={150} />}
      {layout === 'list'
        ? <Cell grow><DataTable aria-label="Tecnologie" columns={columns} rows={rows} rowId={row => row.key} fill current={current} onRowPress={open} empty={empty} /></Cell>
        : <Rest label="Griglia delle tecnologie"><Column gap="xl" pad="xs">
          {!rows.length && empty}
          {categories.slice(1).map(({ value, label }) => {
            const of = rows.filter(row => row.category === value);
            return of.length > 0 && <Section key={value} title={label} level={3} icon={<Icon name="tag" />} gap="md">
              <Grid min="sm" stretch={false}>{of.map(row => <TechnologyCard key={row.key} row={row} current={row.key === current} onOpen={() => open(row)} />)}</Grid>
            </Section>;
          })}
        </Column></Rest>}
    </Board>
  );
}

// -- the modules -------------------------------------------------------------------------------------------------------

const unitDetail = (unit: Unit): Detail => ({ id: 'premap.unit', key: unit.id, title: 'Modulo', icon: 'package', name: unit.name, content: <>
  {unit.description && <Text as="p" variant="soft">{unit.description}</Text>}
  <DescriptionList items={unitFacts(unit)} />
</> });

function Provenance() {
  const s = useModel();
  const c = ctx(s);
  return c && <>
    <DescriptionList items={provenanceFacts(c, s.premap)} />
    <List label="Che cosa prova" items={PROVENANCE_NOTES.map(text => <Text>{text}</Text>)} />
  </>;
}
const PROVENANCE: Detail = { id: 'premap.provenance', title: 'Da dove vengono i moduli', icon: 'info', name: <RunName />, content: <Provenance /> };

// In the drawer of the step of the modules.
export function ModulesSource() {
  const { show } = useFrame();
  return <Cell align="start"><Button variant="ghost" size="sm" onClick={() => show(PROVENANCE)}><Icon name="info" />Da dove vengono</Button></Cell>;
}

const DEPENDENCY_COLUMNS: readonly DataColumn<DependencyRow>[] = [
  { id: 'name', header: 'Dipendenza', grow: true, sortValue: row => row.dependency.name.toLowerCase(), cell: row => <Text variant="strong" truncate>{row.dependency.name}</Text> },
  { id: 'module', header: 'Modulo', sortValue: row => row.module, cell: row => row.module },
  { id: 'wanted', header: 'Richiesta', sortValue: row => row.dependency.version ?? '', cell: ({ dependency: { version } }) => (version ? <Text mono>{version}</Text> : <Text variant="note">—</Text>) },
  { id: 'resolved', header: 'Risolta', sortValue: row => row.dependency.resolved_version ?? '',
    cell: ({ dependency: { resolved_version } }) => (resolved_version ? <Text mono>{resolved_version}</Text> : <Text variant="note">—</Text>) },
  { id: 'installed', header: 'Installata', sortValue: row => row.dependency.installed_version ?? '',
    cell: ({ dependency: { installed_version } }) => (installed_version ? <Text mono>{installed_version}</Text> : <Text variant="note">—</Text>) },
  { id: 'scope', header: 'Gestore', sortValue: row => row.dependency.scope, cell: row => <Text variant="soft">{row.dependency.scope}</Text> },
];
const DEPENDENCIES = { query: '', scope: ALL };
const DEPENDENCY = 'premap.dependency';

function Modules({ premap }: Shown) {
  const s = useModel();
  const { search, field, show, close, detail } = useFrame();
  const tight = useTight(), unit = unitOf(premap, s.kept.treeSelected);
  const [chosen, choose] = useChosen('find_modules', DEPENDENCIES);
  const { treeOpen, treeSelected } = s.kept;
  const nodes = useMemo(() => [{ id: ALL, name: 'Tutti i moduli', icon: 'layers' as const }, ...unitTree(premap.units)], [premap]);
  const expanded = useMemo(() => openBranches(nodes, treeOpen), [nodes, treeOpen]);
  const all = useMemo(() => dependencyRows(premap.units), [premap]), scopes = useMemo(() => scopeFacet(all), [all]);
  const rows = useMemo(() => dependenciesIn(all, chosen, unit), [all, chosen.query, chosen.scope, unit]);
  const clear = () => { choose(DEPENDENCIES); model.keep({ treeSelected: '' }); field?.focus(); };
  // The module pressed filters the dependencies, and is in the details: closing them leaves the filter.
  const press = (id: string) => {
    const pressed = unitOf(premap, id);
    model.keep({ treeSelected: pressed ? id : '' });
    if (pressed) show(unitDetail(pressed));
    else close();
  };
  return (
    <Board name="modules" first startLabel="Moduli" endLabel="Dipendenze" size={300} start={<>
      <Section title="Moduli" level={3} icon={<Icon name="structure" />}>
        {premap.units.length ? <Tree aria-label="Moduli" nodes={nodes} selected={unit ? treeSelected : ALL} expanded={expanded}
          onSelect={press} onExpandedChange={open => model.keep({ treeOpen: keptBranches(nodes, treeOpen, open) })} />
          : <Text as="p" variant="muted">Nessun modulo trovato.</Text>}
      </Section>
      {scopes.length > 2 && <Facet title="Gestore" icon="tag" value={chosen.scope} rows={scopes} onChange={scope => choose({ scope })} />}
    </>}>
      <Search field={search} label="Cerca una dipendenza" value={chosen.query} onChange={query => choose({ query })}
        said={plural(rows.length, 'dipendenza', 'dipendenze') + (unit ? ` di ${unit.name}` : '')}
        on={chosen.query !== '' || chosen.scope !== ALL || unit !== null} onClear={clear} />
      <Cell grow><DataTable aria-label="Dipendenze" columns={useColumns(DEPENDENCY_COLUMNS, ['name', 'wanted', 'installed'])} rows={rows} rowId={row => row.id} fill virtual={!tight}
        current={detail?.id === DEPENDENCY ? detail.key : null}
        empty={<Empty title="Nessuna dipendenza" description={all.length ? 'Questo modulo non ne dichiara, o i filtri le escludono.' : undefined} />}
        onRowPress={row => show({ id: DEPENDENCY, key: row.id, title: 'Dipendenza', icon: 'package', name: row.dependency.name, content: <DescriptionList items={dependencyFacts(row)} /> })} /></Cell>
    </Board>
  );
}

// What the steps found in the repository, read once for the three of them: its part, or why it cannot be read.
function Part({ shows: Page }: { shows: ComponentType<Shown> }) {
  const s = useModel();
  return s.premapError
    ? <Failed title="I risultati del passo non si leggono." cause={s.premapError} retry={model.retryPremap} />
    : s.premap ? <Page premap={s.premap} />
    : <Loading label="Lettura dei risultati…" />;
}

export const FilesResult = () => <Part shows={Files} />;
export const ReadingResult = () => <Part shows={Reading} />;
export const TechnologiesResult = () => <Part shows={Technologies} />;
export const ModulesResult = () => <Part shows={Modules} />;
