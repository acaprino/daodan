// Layout requests to a worker: only the latest answer counts, and a worker that overruns its time, or still computes what nobody waits
// for, is ended: ELK cannot be interrupted, and the next request would spend its own time behind it.
import { FAILURE } from './words.ts';

// `parent` is the node that holds it: one that holds others is as large as they need. In the answer the place of a node is from the
// corner of what holds it, and the points of a line from the corner of the drawing.
export type LayoutGraph = {
  nodes: { id: string; width: number; height: number; parent?: string }[]; edges: { id: string; source: string; target: string }[];
};
export type Point = { x: number; y: number };
export type Layout = { nodes: Record<string, { x: number; y: number; width: number; height: number }>; edges: Record<string, Point[] | null> };
export type WorkerLike = {
  postMessage(message: unknown): void;
  terminate(): void;
  onmessage: ((event: { data: unknown }) => void) | null;
  onerror?: ((event: { message?: string }) => void) | null;
};

export class LayoutError extends Error {
  reason: 'superseded' | 'timeout' | 'failed';
  constructor(reason: 'superseded' | 'timeout' | 'failed', message: string = reason) {
    super(message);
    this.reason = reason;
  }
}

type Pending = { id: number; resolve: (layout: Layout) => void; reject: (error: LayoutError) => void; timer: ReturnType<typeof setTimeout> };

// `make` builds a worker: a new one replaces the worker ended.
export function createLayoutClient(make: () => WorkerLike, timeoutMs = 5000) {
  let worker: WorkerLike | null = null;
  let pending: Pending | null = null;
  let sequence = 0;

  const failWorker = (message: string) => {
    const active = pending;
    pending = null;
    if (active) clearTimeout(active.timer);
    worker?.terminate();
    worker = null;
    active?.reject(new LayoutError('failed', message));
  };

  const ensure = (): WorkerLike => {
    if (worker) return worker;
    const created = make();
    created.onmessage = event => {
      const data = (event.data ?? {}) as { id?: number; layout?: Layout; error?: string };
      if (!pending || data.id !== pending.id) return;  // the answer of a superseded request
      const { resolve, reject, timer } = pending;
      pending = null;
      clearTimeout(timer);
      if (data.error !== undefined || !data.layout) reject(new LayoutError('failed', data.error ?? FAILURE.layoutEmpty));
      else resolve(data.layout);
    };
    created.onerror = event => {
      if (worker !== created) return;
      failWorker(event?.message || FAILURE.layoutEmpty);
    };
    worker = created;
    return created;
  };

  const supersede = () => {
    if (!pending) return;
    clearTimeout(pending.timer);
    pending.reject(new LayoutError('superseded'));
    pending = null;
    worker?.terminate();
    worker = null;
  };

  return {
    request(graph: LayoutGraph, direction: 'RIGHT' | 'DOWN', before?: Layout): Promise<Layout> {
      supersede();
      const id = ++sequence;
      return new Promise<Layout>((resolve, reject) => {
        const timer = setTimeout(() => {
          if (pending?.id !== id) return;
          pending = null;
          worker?.terminate();
          worker = null;
          reject(new LayoutError('timeout', FAILURE.layoutSlow(timeoutMs)));
        }, timeoutMs);
        pending = { id, resolve, reject, timer };
        try {
          ensure().postMessage({ id, graph, direction, before });
        } catch (error) {
          failWorker(error instanceof Error ? error.message : String(error));
        }
      });
    },
    dispose(): void {
      supersede();
      worker?.terminate();
      worker = null;
    },
  };
}
