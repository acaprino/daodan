// The drawer of what waits for the person: the firewall, a card for each tool with its hosts and the four answers; the other
// requests; and what was said, which the shell keeps. It is the inspector's other content: it opens by itself when something new asks
// (`main.tsx`), never takes the focus, and what is answered goes.
import { useEffect } from 'react';
import type { ReactNode } from 'react';
import { useNotices, useWindow } from '@acaprino/sigrid/shell';
import { useFrame } from './frame.tsx';
import { Badge, Button, Card, Cluster, Column, Icon, Section, Switch, Text } from '@acaprino/sigrid/primitives';
import { ItemList, ItemRow, PermissionRequest, SettingRow } from '@acaprino/sigrid/components';
import { List } from '../src/listed.tsx';
import { plural } from '../src/words.ts';
import { KeptCommand } from './command-form.tsx';
import { ASKED_WORDS, askedTitle, busyFor, groupKey, LOCAL_NETWORK_CAUTION, reachesNetwork, REPLY_SCOPES, replyFor, requestFacts } from './egress.ts';
import { answerRow } from './project.ts';
import { ConflictNote } from './project-screen.tsx';
import { requestKeys, requestsOf } from './requests.ts';
import type { HostGroup } from './server.ts';
import { model, useModel } from './use-model.ts';

export const WAITING = (count: number) => (count ? `${plural(count, 'richiesta aspetta', 'richieste aspettano')} la tua risposta.` : 'Nessuna richiesta in attesa.');

function HostsRequest({ group }: { group: HostGroup }) {
  const replying = useModel().hostsReplying, key = groupKey(group);
  return <PermissionRequest
    title={askedTitle(group)}
    caution={reachesNetwork(group) ? LOCAL_NETWORK_CAUTION : undefined}
    items={group.requests.map(request => {
      const facts = requestFacts(request);
      const label = `${request.host}:${facts.port}`;
      return {
        id: label, label, code: true,
        facts: [
          { name: 'Indirizzo', value: <Cluster gap="xs"><Text mono>{facts.address}</Text>{request.network && <Badge variant="secondary" tone="warning">Rete locale</Badge>}</Cluster> },
          { name: 'Dichiarato in', value: facts.declared, code: request.declared_in.length > 0 },
        ],
      };
    })}
    note={ASKED_WORDS}
    scopes={REPLY_SCOPES}
    onAllow={scope => { model.replyHosts(group, replyFor(true, scope)); }}
    onDeny={scope => { model.replyHosts(group, replyFor(false, scope)); }}
    busy={busyFor(replying, key)}
  />;
}

// A part of the drawer, with how many wait in it.
function Part({ title, icon, count, none, children }: { title: string; icon: 'key' | 'tasks' | 'comment'; count: number; none: string; children: ReactNode }) {
  return <Section title={title} level={3} icon={<Icon name={icon} />} gap="md" end={count > 0 && <Badge variant="secondary" tone="warning">{count}</Badge>}>
    {count > 0 ? children : <Text as="p" variant="muted">{none}</Text>}
  </Section>;
}

const clock = new Intl.DateTimeFormat('it-IT', { hour: '2-digit', minute: '2-digit' });
// What was said, the newest first: read once the drawer is closed. A browser has no notices on the desktop.
function Said() {
  const { items, read, clear } = useNotices(), { own } = useWindow(), { desktopNotices } = useModel().kept;
  useEffect(() => read, [read]);
  return <Section title="Notifiche" level={3} icon={<Icon name="notifications" />} gap="md" end={items.length > 0 && <Button variant="ghost" size="sm" onClick={clear}>Svuota</Button>}>
    {items.length > 0
      ? <ItemList aria-label="Notifiche">{items.map(item => <ItemRow key={item.id} plain title={item.text} wrapTitle unread={item.unread} meta={clock.format(item.at)} />)}</ItemList>
      : <Text as="p" variant="muted">Nessuna notifica.</Text>}
    {own && <SettingRow label="Notifiche di Windows" description="Quando arriva una richiesta o termina un’analisi e Daodan non è in primo piano."
      control={<Switch aria-label="Notifiche di Windows" checked={desktopNotices} onCheckedChange={on => model.keep({ desktopNotices: on })} />} />}
  </Section>;
}

export function RequestsDrawer() {
  const s = useModel();
  const { groups, commands, conflicts, answers, asks } = requestsOf(s), busy = s.projectBusy, { go, hush } = useFrame();
  const others = requestKeys({ groups: [], commands, conflicts, answers, asks: [] }).length;
  return <Column gap="xl" data-selectable="">
    <Part title="Firewall" icon="key" count={groups.length} none="Nessuna richiesta di rete.">
      <Text as="p" variant="note">Il container raggiunge solo i registri di pacchetti. Per ogni altro host decidi tu; se rifiuti, l’analisi prosegue e segnala che cosa manca.</Text>
      {groups.map(group => <HostsRequest key={groupKey(group)} group={group} />)}
    </Part>
    <Part title="Esplorazione dell’interfaccia" icon="comment" count={asks.length} none="L’esplorazione non chiede nulla.">
      <Text as="p" variant="note">L’esplorazione aspetta un dato per proseguire. Rispondi nella sua conversazione, in «Esplorazione».</Text>
      <Cluster><Button variant="outline" onClick={() => { hush(); go(() => model.navigate('exploration')); }}>Apri la conversazione</Button></Cluster>
    </Part>
    <Part title="Altre richieste" icon="tasks" count={others} none="Nessuna richiesta.">
      {commands.map(command => <Card key={JSON.stringify([command.kind, command.root, command.runner])}><KeptCommand command={command} /></Card>)}
      {conflicts.map(conflict => <Column key={conflict.conflict_id}>
        <Text variant="strong" pre>{conflict.key ?? conflict.object_id}</Text>
        <ConflictNote conflict={conflict} />
      </Column>)}
      {/* The network answers of a file received from someone: none applies until the person confirms them, all or none. */}
      {answers.length > 0 && <Card as="article" aria-label="Permessi di rete di un file ricevuto">
        <Column gap="xs">
          <Text variant="strong">Permessi di rete di un file ricevuto</Text>
          <Text variant="note">Li hanno dati altri: valgono solo se li confermi. Quelli non confermati tornano a chiedere.</Text>
        </Column>
        <List label="Permessi da confermare" items={answers.map(item => {
          const { name, about } = answerRow(item);
          return <><Text mono>{name}</Text><Text variant="note" pre>{about}</Text></>;
        })} />
        <Cluster>
          <Button variant="outline" loading={busy === 'answers'} disabled={busy !== ''} onClick={() => { model.confirmAnswers(true); }}>Conferma</Button>
          <Button variant="ghost" loading={busy === 'no answers'} disabled={busy !== ''} onClick={() => { model.confirmAnswers(false); }}>Non confermare</Button>
        </Cluster>
      </Card>}
    </Part>
    <Said />
  </Column>;
}
