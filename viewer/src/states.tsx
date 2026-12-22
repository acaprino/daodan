// What both pages say while something is read, and where it could not be.
import type { ReactNode } from 'react';
import { focusContent } from '@acaprino/sigrid/shell';
import { Button, Column, Icon, Progress, Text } from '@acaprino/sigrid/primitives';
import { Note } from '@acaprino/sigrid/components';

export function Loading({ label }: { label: string }) {
  return <Column aria-busy><Progress aria-label={label} value={null} /></Column>;
}

// What failed, and why. With `retry` the note goes when it is asked again, and its button with it: the focus goes to the content,
// unless `retry` takes it nearer. `actions`: what else can be done.
export function Failed({ title, cause, retry, actions }: { title: string; cause?: string | null; retry?: () => void; actions?: ReactNode }) {
  const again = () => { focusContent(); retry?.(); };
  return <Note tone="error" title={title} actions={retry && <><Button variant="outline" onClick={again}><Icon name="refresh" />Riprova</Button>{actions}</>}>
    {cause && <Text pre data-selectable="">{cause}</Text>}
  </Note>;
}

// A graph without its layout. One too large to be laid out has a part that can be (`part.ts`): `showPart` draws it, and the person goes on.
export function NotLaidOut({ cause, retry, showPart, actions }: { cause: string; retry: () => void; showPart?: (() => void) | false; actions?: ReactNode }) {
  return <Failed title="Impossibile disporre il grafo" cause={cause} retry={retry} actions={<>
    {showPart && <Button onClick={() => { focusContent(); showPart(); }}>Mostra una parte del grafo</Button>}
    {actions}
  </>} />;
}
