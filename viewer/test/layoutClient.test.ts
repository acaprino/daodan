import { mock, test } from 'node:test';
import assert from 'node:assert/strict';
import { createLayoutClient, LayoutError } from '../src/layoutClient.ts';
import type { Layout, WorkerLike } from '../src/layoutClient.ts';

class FakeWorker implements WorkerLike {
  onmessage: ((event: { data: unknown }) => void) | null = null;
  onerror: ((event: { message?: string }) => void) | null = null;
  posted: { id: number; before?: Layout }[] = [];
  terminated = false;
  failPost: Error | null = null;
  postMessage(message: unknown) {
    if (this.failPost) throw this.failPost;
    this.posted.push(message as { id: number; before?: Layout });
  }
  terminate() { this.terminated = true; }
  answer(id: number, layout: Layout) { this.onmessage?.({ data: { id, layout } }); }
  crash(message: string) { this.onerror?.({ message }); }
}

const graph = { nodes: [{ id: 'a', width: 10, height: 10 }], edges: [] };
const layout = (x: number): Layout => ({ nodes: { a: { x, y: 0, width: 10, height: 10 } }, edges: {} });

test('a request superseded by a newer one is rejected, and the worker that computes it is ended', async () => {
  const workers: FakeWorker[] = [];
  const client = createLayoutClient(() => { const worker = new FakeWorker(); workers.push(worker); return worker; });
  const first = client.request(graph, 'RIGHT');
  const second = client.request(graph, 'RIGHT');
  assert.deepEqual([workers.length, workers[0].terminated], [2, true]);  // ELK cannot be interrupted, and the newer request does not wait behind it
  workers[0].answer(workers[0].posted[0].id, layout(1));  // late answer of the first request: dropped
  workers[1].answer(workers[1].posted[0].id, layout(2));
  await assert.rejects(first, (error: unknown) => error instanceof LayoutError && error.reason === 'superseded');
  assert.equal((await second).nodes.a.x, 2);
  const third = client.request(graph, 'RIGHT');  // nothing computes: the same worker
  workers[1].answer(workers[1].posted[1].id, layout(3));
  assert.deepEqual([(await third).nodes.a.x, workers.length], [3, 2]);
});

test('a layout past its deadline ends the worker and the next request gets a new one', async () => {
  mock.timers.enable({ apis: ['setTimeout'] });
  try {
    const workers: FakeWorker[] = [];
    const client = createLayoutClient(() => { const worker = new FakeWorker(); workers.push(worker); return worker; }, 5000);
    const slow = client.request(graph, 'DOWN');
    mock.timers.tick(5000);
    await assert.rejects(slow, (error: unknown) => error instanceof LayoutError && error.reason === 'timeout' && error.message === 'la disposizione ha richiesto più di 5000 ms');
    assert.equal(workers[0].terminated, true);
    const again = client.request(graph, 'DOWN');
    assert.equal(workers.length, 2);
    workers[1].answer(workers[1].posted[0].id, layout(3));
    assert.equal((await again).nodes.a.x, 3);
  } finally {
    mock.timers.reset();
  }
});

test('a previous layout is forwarded to the worker so surviving nodes keep their places', async () => {
  const workers: FakeWorker[] = [];
  const client = createLayoutClient(() => { const worker = new FakeWorker(); workers.push(worker); return worker; });
  const prior = layout(42);
  const pending = client.request(graph, 'RIGHT', prior);
  assert.deepEqual(workers[0].posted[0].before, prior);
  workers[0].answer(workers[0].posted[0].id, layout(42));
  assert.equal((await pending).nodes.a.x, 42);
});

test('a worker crash rejects immediately, resets the worker, and lets the next request succeed', async () => {
  const workers: FakeWorker[] = [];
  const client = createLayoutClient(() => { const worker = new FakeWorker(); workers.push(worker); return worker; }, 5000);
  const first = client.request(graph, 'RIGHT');
  workers[0].crash('worker crashed');
  await assert.rejects(first, (error: unknown) => error instanceof LayoutError && error.reason === 'failed' && error.message === 'worker crashed');
  assert.equal(workers[0].terminated, true);
  const second = client.request(graph, 'RIGHT');
  assert.equal(workers.length, 2);
  workers[1].answer(workers[1].posted[0].id, layout(7));
  assert.equal((await second).nodes.a.x, 7);
});

test('a synchronous postMessage failure clears the pending request and replaces the worker', async () => {
  const workers: FakeWorker[] = [];
  const client = createLayoutClient(() => {
    const worker = new FakeWorker();
    if (workers.length === 0) worker.failPost = new Error('clone failed');
    workers.push(worker);
    return worker;
  }, 5000);
  await assert.rejects(
    client.request(graph, 'RIGHT'),
    (error: unknown) => error instanceof LayoutError && error.reason === 'failed' && error.message === 'clone failed',
  );
  assert.equal(workers[0].terminated, true);
  const next = client.request(graph, 'RIGHT');
  workers[1].answer(workers[1].posted[0].id, layout(9));
  assert.equal((await next).nodes.a.x, 9);
});
