// The step on the screen: its title, what it asks, and what it shows; and its foot, in the window's action bar.
// Sigrid's `Wizard` is not it: its path is a row alone, its steps go one after the other, and its buttons are in the content. What it does
// is kept: the way back is off on the first step, and the step takes the focus when it changes, named by its title.
import { useEffect, useId } from 'react';
import type { ComponentType, KeyboardEvent, ReactNode } from 'react';
import { useFocusKept } from '@acaprino/sigrid/shell';
import { useMedia } from '@acaprino/sigrid';
import { Button, Cell, Cluster, Column, Icon, Spacer, Split, Text } from '@acaprino/sigrid/primitives';
import type { Advice } from './advice.ts';
import { ScreenPanel, useFrame } from './frame.tsx';
import { repositorySlug } from './repository.ts';
import { footOf, pathRows, REPOSITORY } from './path.ts';
import { StepTools } from './step-tools.tsx';
import type { Stage } from './storage.ts';
import { model, useModel } from './use-model.ts';
import { useNarrow, useTight } from './work.tsx';

const STEP = 'step';
export const STEP_FORM = 'step-form';  // the fields of a step, which the solid button sends
export const focusStep = () => document.getElementById(STEP)?.focus({ preventScroll: true });

// What the solid button does, and Enter on a field of the step or on the step itself.
export function useGoOn(): () => void {
  const { go } = useFrame();
  return () => {
    const { off, busy, act } = footOf(model.snapshot());
    if (off || busy) return;
    if (act === 'graph') go(model.showFullGraph);
    else if (act === 'engine') go(model.chooseEngine);
    else if (act === 'select') model.selectRepository();
    else if (act === 'verify') {
      model.verifyRepositoryUrl();
      if (!repositorySlug(model.snapshot().kept.repositoryUrl)) document.getElementById(STEP_FORM)?.querySelector('input')?.focus();
    } else model.selectStage(act);
  };
}

// Its number and title are its place on the path and its words there; beside them what it does, or what came out of it where its
// page is all for a list or a graph. `fill`: its page takes the room there is, and its lists scroll by themselves; `bare`: to its edges too; `Tools`: what its header has of its own; `path`:
// the way through the steps, where it is not beside them.
export function Step({ stage, line, badge, advice = [], fill = false, bare = false, Tools, path, children }: {
  stage: Stage; line: ReactNode; badge?: ReactNode; advice?: readonly Advice[]; fill?: boolean; bare?: boolean; Tools?: ComponentType; path?: ReactNode; children: ReactNode;
}) {
  const rows = pathRows(useModel()), at = rows.findIndex(row => row.id === stage), name = rows[at]?.label ?? stage, title = at > 0 ? `${at}. ${name}` : name;
  const { close } = useFrame();
  const goOn = useGoOn();
  const narrow = useNarrow(), tight = useTight(), roomy = useMedia('(width >= 1400px)');
  useEffect(() => close, []);  // the details are of the step
  const enter = (event: KeyboardEvent) => {
    if (event.key !== 'Enter' || event.repeat || event.target !== event.currentTarget) return;
    event.preventDefault();
    goOn();
  };
  const said = fill && advice[0] ? <Text tone={advice[0].tone === 'warning' ? 'warning' : advice[0].tone === 'error' ? 'danger' : undefined}>{advice[0].title}</Text> : line;
  const own = Tools && !roomy && <Cluster><Tools /></Cluster>;
  const row = path && own && narrow ? <Cell grow><Column>{path}{own}</Column></Cell> : (path || own) && <>{path}{own}</>;  // a phone has no room for the two side by side
  return <ScreenPanel title={title} subtitle={!narrow && said} tools={row}
    actions={<>{Tools && roomy && <Tools />}{!narrow && badge}<StepTools stage={stage} name={name} advice={advice} /></>}>
    <Column id={STEP} role="group" aria-label={title} tabIndex={-1} onKeyDown={enter} fill={fill && (bare || !tight)} pad={bare ? undefined : 'lg'} gap="lg">
      {/* on a phone the path above already says the step's state: the badge is said once */}
      {narrow && !bare && (path ? <Text as="p" variant="soft">{said}</Text> : <Split><Text variant="soft">{said}</Text>{badge}</Split>)}
      {children}
    </Column>
  </ScreenPanel>;
}

// The foot never moves: the way back at the start, the one solid action at the end. Where the two and the note do not fit in a row, the
// note has a line of its own, which is always there.
export function StepFoot() {
  const s = useModel();
  const why = useId();
  const narrow = useNarrow();
  const goOn = useGoOn();
  useFocusKept(narrow);
  const { back, label, off, busy, note } = footOf(s);
  const asks = !s.planGraph && s.kept.analysisStage === REPOSITORY;
  const said = <Text id={why} variant="note">{note}</Text>;
  const backward = <Button variant="outline" disabled={back === null} onClick={() => { if (back) model.selectStage(back); }}><Icon name="back" />Indietro</Button>;
  const forward = <Button type={asks ? 'submit' : 'button'} form={asks ? STEP_FORM : undefined} onClick={asks ? undefined : goOn}
    disabled={off} loading={busy !== ''} loadingText={busy || undefined} aria-describedby={why}>{label}</Button>;
  return narrow ? <Cell grow><Column>{said}<Split>{backward}{forward}</Split></Column></Cell>
    : <>{backward}<Spacer />{said}{forward}</>;
}
