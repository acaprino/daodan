// The sidebar of the map: the flows are its places (the whole map, or one flow), the visible nodes and open groups its things.
import type { SidebarState } from '@acaprino/sigrid/shell';
import { Button, Count, Icon, Text } from '@acaprino/sigrid/primitives';
import { ItemRow } from '@acaprino/sigrid/components';
import { NavItem, Sidebar, SidebarGroup, SidebarRow, useAppShell } from '@acaprino/sigrid/layout';
import { FLOW_ICON } from './icons.ts';
import { Mark } from './mark.tsx';
import type { Model, Phase, Shown } from './model.ts';
import { flowLine, nodeMeta, nodeName, thingIcon } from './names.ts';
import { isOpenGroup, markOf, opens } from './projection.ts';
import type { Thing } from './projection.ts';
import { inOrder } from './scene.ts';
import { Failed, Loading } from './states.tsx';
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
  // The first press of a double click chooses, and where a part of the graph is drawn the list changes under the pointer: the second is for the same thing.
  const press = (thing: Thing, count: number) => {
    const at = count === 2 ? things.find(item => item.id === state.selected) ?? thing : thing;
    if (count === 2 && (isOpenGroup(at) || opens(at))) toggle(at.id); else choose(at.id);
  };
  const labels = new Map(things.map(thing => [thing.id, nodeName(thing)]));
  const count = visible.nodes.length;
  const head = <SidebarRow>Mappa{phase === 'ready' && <> <Count value={count} label={count === 1 ? 'elemento visibile' : 'elementi visibili'} /></>}</SidebarRow>;

  return <Sidebar aria-label="Mappa" header={head} {...sidebar}>
    {phase === 'ready' ? <>
      <SidebarGroup label="Flussi" icon={<Icon name={FLOW_ICON} />}>
        <NavItem icon={<Icon name="all" />} current={state.flow === null} onClick={() => dispatch({ type: 'flow', ref: null })}>Tutta la mappa</NavItem>
        {flows.map(flow => {
          return <NavItem key={flow.ref} icon={<Icon name={FLOW_ICON} />} current={flow.ref === state.flow} description={flowLine(flow)} onClick={() => toFlow(flow.ref)}
            end={<Count value={flow.steps} label={flow.steps === 1 ? 'passo' : 'passi'} reserve />}>
            {flow.name}</NavItem>;
        })}
      </SidebarGroup>
      {!rail && (model.flowListFailure
        ? <Failed title="Flussi non letti" cause={model.flowListFailure} retry={model.retry} />
        : !flows.length && (model.flowListFailure === null
          ? <Loading label="Carico i flussi…" />
          : <Text as="p" variant="muted">Nessun flusso.</Text>))}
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
          onClick={event => press(thing, event.detail)}
          controlSide="end"
          control={canToggle && <Button variant="ghost" size="xs" aria-label={`${open ? 'Chiudi' : 'Apri'} ${name}`} onClick={() => toggle(thing.id)}>{open ? 'Chiudi' : 'Apri'}</Button>} />;
      })}</SidebarGroup>}
    </> : !rail && <Text as="p" variant="muted">{NO_MAP[phase]}</Text>}
  </Sidebar>;
}
