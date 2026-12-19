import { test } from 'node:test';
import assert from 'node:assert/strict';
import { availableRuns, readEvents, runAddress } from '../src/runs.ts';

const page = (cursor: number, event: string, more = false) => ({
  events: [{ cursor, event, timestamp: 'today', message: '' }], next_cursor: cursor, has_more: more,
});

test('the first poll also refreshes the map for changes on any page', async () => {
  for (const event of ['phase_completed', 'modules_refreshed', 'modules_proposed', 'snapshot_refreshed', 'index_refreshed']) {
    const batch = await readEvents(0, async cursor => cursor ? page(2, 'message') : page(1, event, true));
    assert.ok(batch);
    assert.equal(batch.refresh, true);
    assert.deepEqual(batch.events.map(item => item.cursor), [1, 2]);
    assert.equal(batch.cursor, 2);
  }
  assert.equal((await readEvents(2, async () => page(3, 'message')))?.refresh, false);
});

test('a failed or cancelled page leaves the whole batch for a retry', async () => {
  const asked: number[] = [];
  let fail = true;
  const read = async (after: number) => {
    asked.push(after);
    if (after === 4) return page(5, 'phase_completed', true);
    if (fail) throw new Error('offline');
    return page(6, 'message');
  };
  await assert.rejects(readEvents(4, read), /offline/);
  fail = false;
  assert.equal((await readEvents(4, read))?.refresh, true);
  assert.deepEqual(asked, [4, 5, 4, 5]);
  assert.equal(await readEvents(4, async after => after === 4 ? page(5, 'message', true) : undefined), undefined);
  await assert.rejects(readEvents(4, async () => page(4, 'message', true)), /cursore/);
});

test('unreadable runs keep their cause and a run switch preserves the token and location', () => {
  const broken = { run_id: 'a', readable: false, error: 'damaged' };
  const good = { run_id: 'b', readable: true };
  assert.deepEqual(availableRuns({ runs: [broken, good] }), { ids: ['b'], unreadable: 'a · damaged' });
  assert.deepEqual(availableRuns({ runs: [broken] }).ids, []);
  const url = 'http://localhost/map/?token=a%2Bb&run=old#here';
  assert.equal(runAddress(url, 'b'), 'http://localhost/map/?token=a%2Bb&run=b#here');
});
