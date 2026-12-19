// The live explorer reads the journal by cursor. A failed page must leave the
// caller's cursor at the start of the batch, including during the initial read.
export type LiveEvent = { cursor: number; timestamp: string; event: string; message: string; phase?: number };
export type EventsPage = { events: LiveEvent[]; next_cursor: number; has_more: boolean };
export type Runs = {
  runs: { run_id: string; readable: boolean; error?: string }[];
  session?: boolean;
  target?: string;
};

const graphChanges = new Set([
  'phase_completed', 'modules_refreshed', 'modules_proposed', 'snapshot_refreshed', 'index_refreshed',
]);

export async function readEvents(after: number, page: (cursor: number) => Promise<EventsPage | undefined>) {
  let cursor = after, refresh = false;
  const events: LiveEvent[] = [];
  for (;;) {
    const next = await page(cursor);
    if (!next) return;
    if (next.has_more && next.next_cursor <= cursor) throw new Error('Il cursore degli eventi non avanza.');
    events.push(...next.events);
    refresh ||= next.events.some(item => graphChanges.has(item.event) && item.cursor > after);
    cursor = next.next_cursor;
    if (!next.has_more) return { cursor, events, refresh };
  }
}

export function availableRuns({ runs }: Runs) {
  const ids = runs.filter(item => item.readable).map(item => item.run_id);
  const unreadable = runs.filter(item => !item.readable)
    .map(item => [item.run_id, item.error].filter(Boolean).join(' · ')).join('\n');
  return { ids, unreadable };
}

export function runAddress(address: string, run: string) {
  const next = new URL(address);
  if (run) next.searchParams.set('run', run);
  else next.searchParams.delete('run');
  return next.href;
}
