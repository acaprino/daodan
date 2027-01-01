// The places of what is in view, from ELK in its worker, shared by the map and the App. Until the answer for a new
// layout comes, the last one stays on the canvas; the previous layout is passed on the next request in the same
// direction so surviving nodes keep their layers and order, unless the caller wants each layout anew (`keepPlaces`).
import { useEffect, useRef, useState } from 'react';
import { causeOf } from './http.ts';
import { createLayoutClient } from './layoutClient.ts';
import type { Layout, LayoutGraph } from './layoutClient.ts';

export function useLayout<T>(
  drawing: T,
  key: string,
  direction: 'RIGHT' | 'DOWN',
  ready: boolean,
  hasNodes: boolean,
  graphOf: (drawing: T) => LayoutGraph,
  keepPlaces = true,
) {
  const [placed, setPlaced] = useState<{ key: string; drawing: T; layout: Layout } | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const client = useRef<ReturnType<typeof createLayoutClient> | null>(null);
  const latest = useRef<{ direction: 'RIGHT' | 'DOWN'; layout: Layout } | null>(null);
  const lastDrawn = useRef<T>(drawing);
  const wanted = ready && hasNodes;
  const current = placed?.key === key;
  if (current) lastDrawn.current = drawing;
  useEffect(() => {
    client.current = createLayoutClient(() => new Worker(new URL('./layout.worker.ts', import.meta.url), { type: 'module' }) as never);
    return () => client.current?.dispose();
  }, []);
  useEffect(() => {
    setFailure(null);
    if (!ready) { latest.current = null; setPlaced(null); }  // another run starts with nothing of the last one
    if (!wanted || current) return;
    let left = false;
    const before = keepPlaces && latest.current?.direction === direction ? latest.current.layout : undefined;
    client.current!.request(graphOf(drawing), direction, before)
      .then(layout => {
        if (!left) {
          latest.current = { direction, layout };
          lastDrawn.current = drawing;
          setPlaced({ key, drawing, layout });
        }
      })
      .catch(reason => { if (!left) setFailure(causeOf(reason)); });
    return () => { left = true; };
  }, [key, ready, attempt]);
  return {
    layout: placed?.layout, drawing: placed && !current ? lastDrawn.current : drawing, drawn: current,
    waiting: wanted && !current && failure === null, failure, retry: () => setAttempt(count => count + 1),
  };
}
