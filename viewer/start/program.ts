// What the page asks of the program it is inside (apps/desktop/src-tauri/src/life.rs), and nothing else.
import { invoke } from '@tauri-apps/api/core';
import { listen } from '@tauri-apps/api/event';
import type { UnlistenFn } from '@tauri-apps/api/event';

// What the server does, and why where it is not there.
export type State = 'starting' | 'restarting' | 'failed' | 'stopped';
export type Told = [state: State, cause: string];

// Tells the state, and again at every change; listening first, so that none is lost.
export function follow(tell: (told: Told) => void, onError?: (error: unknown) => void): () => void {
  let active = true;
  let stop: UnlistenFn | undefined;
  const ask = () => {
    void invoke<Told>('start_state').then(
      told => { if (active) tell(told); },
      error => { if (active) onError?.(error); },
    );
  };
  void listen('server-state', ask).then(
    unlisten => {
      if (!active) { unlisten(); return; }
      stop = unlisten;
      ask();
    },
    error => { if (active) onError?.(error); },
  );
  return () => {
    active = false;
    stop?.();
  };
}

export const startAgain = (): Promise<void> => invoke('start_again');
