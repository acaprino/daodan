// What waits for the person's answer, all in one place: the hosts a tool asked to reach, the commands someone else proposes,
// the conflicts of the project file, the network answers of one received and what the UI exploration asks. It draws nothing.
import { askKeys } from './dialogue.ts';
import { groupKey, waits } from './egress.ts';
import { answersKey, openConflicts } from './project.ts';
import type { Conflict, NetworkAnswer } from './project.ts';
import type { Command, HostGroup } from './server.ts';
import type { Snapshot } from './snapshot.ts';

// `asks`: the requests of the UI exploration that wait, by their ids: they are answered in its conversation.
export type Requests = { groups: HostGroup[]; commands: Command[]; conflicts: Conflict[]; answers: NetworkAnswer[]; asks: string[] };
export const requestsOf = (s: Pick<Snapshot, 'server' | 'project'>): Requests => ({
  groups: (s.server?.egress ?? []).filter(waits),
  commands: (s.server?.commands ?? []).filter(command => command.grade === 'proposto'),
  conflicts: openConflicts(s.project), answers: s.project?.answers ?? [], asks: askKeys(s.server?.dialogue),
});

// One for each thing to answer: a group of hosts is answered together, and so are the answers of a file. It stays the same while what
// is asked does.
export const requestKeys = ({ groups, commands, conflicts, answers, asks }: Requests): string[] => [
  ...groups.map(group => `hosts ${groupKey(group)}`),
  ...commands.map(({ kind, root, runner, argv }) => `command ${JSON.stringify([kind, root, runner ?? null, argv])}`),
  ...conflicts.map(({ conflict_id }) => `conflict ${conflict_id}`),
  ...(answers.length ? [`answers ${answersKey(answers)}`] : []),
  ...asks,
];

// Whether something asks that the person has not closed the drawer on.
export const asksNow = (keys: readonly string[], closed: readonly string[]) => keys.some(key => !closed.includes(key));
