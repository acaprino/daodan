// The sidebar of the map: the flows are its places (the whole map, or one flow), the visible nodes and open groups its things.
import type { SidebarState } from '@acaprino/imago';
import { Badge, Button, Count, Icon, Text } from '@acaprino/sigrid/primitives';
import { ItemRow } from '@acaprino/sigrid/components';
import { NavItem, Sidebar, SidebarGroup, SidebarRow, useAppShell } from '@acaprino/sigrid/layout';
import { FLOW_ICON } from './icons.ts';
import { Mark } from './mark.tsx';
import type { Model, Phase, Shown } from './model.ts';
import { entryName, nodeMeta, nodeName, thingIcon } from './names.ts';
import { divergenceSummary } from './profiles.ts';
import { isOpenGroup, markOf, opens } from './projection.ts';
import { inOrder } from './scene.ts';
import { imageOf } from './server.ts';

const NO_MAP: Record<Exclude<Phase, 'ready'>, string> = {
  none: 'Nessuna mappa: non ci sono run.',
  failed: 'Nessuna mappa: la vista non si legge.',
  loading: 'In attesa della mappa.',
};

type NavigationProps = { model: Model; phase: Phase; show: (asked: Shown) => void; sidebar: SidebarState };

export function Navigation({ model, phase, show, sidebar }: NavigationProps) {
  const { collapsed, onOpenChange } = sidebar;
  const { state, dispatch, view, visible, flows } = model;
  const shell = useAppShell();
  const rail = shell.sidebar === 'rail' || (shell.sidebar === 'full' && collapsed);

  const toFlow = (ref: string) => { dispatch({ type: 'select', id: null }); dispatch({ type: 'flow', ref }); show({ flow: ref }); };
  const toggle = (id: string) => { dispatch({ type: 'toggleGroup', id, view }); onOpenChange(false); };
  const choose = (id: string) => { dispatch({ type: 'select', id }); show({ id }); onOpenChange(false); };

  const things = inOrder(visible.nodes, visible.open);
  const labels = new Map(things.map(thing => [thing.id, nodeName(thing)]));
  const count = visible.nodes.length;
  const head = <SidebarRow>Mappa{phase === 'ready' && <> <Count value={count} label={count === 1 ? 'elemento visibile' : 'elementi visibili'} /></>}</SidebarRow>;

  return <Sidebar aria-label="Mappa" header={head} {...sidebar}>
    {phase === 'ready' ? <>
      <SidebarGroup label="Flussi" icon={<Icon name={FLOW_ICON} />}>
        <NavItem icon={<Icon name="all" />} current={state.flow === null} onClick={() => dispatch({ type: 'flow', ref: null })}>Tutta la mappa</NavItem>
        {flows.map(flow => {
          const divLabel = divergenceSummary(flow.divergences);
          return <NavItem key={flow.ref} icon={<Icon name={FLOW_ICON} />} current={flow.ref === state.flow} description={entryName(flow.entry_kind)} onClick={() => toFlow(flow.ref)}
            end={<>{divLabel && <Badge variant="secondary">{divLabel}</Badge>}{!flow.complete && <Badge variant="secondary">incompleto</Badge>}<Count value={flow.steps} label={flow.steps === 1 ? 'passo' : 'passi'} reserve /></>}>
            {flow.name}</NavItem>;
        })}
      </SidebarGroup>
      {!flows.length && !rail && <Text as="p" variant="muted">Nessun flusso: questo run non ha regole di collegamento (codebase_map_flows).</Text>}
      {!rail && things.length > 0 && <SidebarGroup label="Elementi visibili" icon={<Icon name="bulletList" />}>{things.map(thing => {
        const name = nodeName(thing);
        const open = isOpenGroup(thing);
        const canToggle = open || opens(thing);
        const parent = open ? thing.parent : thing.group;
        const meta = open ? 'aperto sul posto' : nodeMeta(thing);
        return <ItemRow key={thing.id} title={name}
          description={[meta, parent !== null && `in ${labels.get(parent) ?? parent}`].filter(Boolean).join(' · ')}
          leading={<Mark image={imageOf(markOf(thing))} icon={thingIcon(thing)} />}
          current={state.selected === thing.id}
          onClick={event => { if (canToggle && event.detail === 2) toggle(thing.id); else choose(thing.id); }}
          controlSide="end"
          control={canToggle && <Button variant="ghost" size="xs" aria-label={`${open ? 'Chiudi' : 'Apri'} ${name}`} onClick={() => toggle(thing.id)}>{open ? 'Chiudi' : 'Apri'}</Button>} />;
      })}</SidebarGroup>}
    </> : !rail && <Text as="p" variant="muted">{NO_MAP[phase]}</Text>}
  </Sidebar>;
}
