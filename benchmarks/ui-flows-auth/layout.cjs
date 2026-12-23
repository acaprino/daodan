'use strict';
// What one press moves, covers, takes away or draws again among the controls the explorer already read (`layout.md`).
// Outside the product: `layout_driver.py` puts it into a copy of `daodan/core/dynamic/explore.cjs`.
//
// Playwright gives the controls and a handle to each. Its own boxes (`ariaSnapshotJSON({ boxes: true })`) and references
// were evaluated for the measure itself: a reference changes with the name of the control («Open» that becomes
// «Close»), so the same element would read as another one, and neither says what is in front. They check it instead
// (`agreement`). The page answers the rest with the platform's `getBoundingClientRect` and `elementFromPoint`.
const STILL = 1000, IDLE = 250; // ms: how long a page may take to stop, a page left alone
const SHOWN = 10; // examples kept for each clue; `counts` has them all
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const keyOf = c => `${c.role}\0${c.name}\0${c.occurrence}`;
const named = ({ role, name, occurrence }) => ({ role, name, occurrence });

// In the page, one pass for all: null for an element that is not shown, else its corner and who is at its centre.
// With `still` the page is read until two reads, two drawn frames apart, are equal and no animation with an end is
// running, or for that many ms (`unsettled`).
const READ = async ([elements, still]) => {
  const round = value => Math.round(value * 10) / 10;
  const up = node => node.assignedSlot || node.parentElement || node.getRootNode().host || null;
  const describe = node => {
    let named = node;
    while (up(named) && !named.id && !named.getAttribute('role')) named = up(named);
    const of = named.id || named.getAttribute('role') ? named : node, role = of.getAttribute('role');
    return `${of.localName}${of.id ? `#${of.id}` : ''}${role ? `[role=${role}]` : ''}`.slice(0, 80);
  };
  const scroll = document.scrollingElement;
  const read = () => ({ scroll: scroll ? [round(scroll.scrollLeft), round(scroll.scrollTop)] : [0, 0], controls: elements.map(element => {
    if (!element?.isConnected || !element.checkVisibility({ visibilityProperty: true })) return null;
    const { x, y, width, height } = element.getBoundingClientRect();
    if (!width || !height) return null;
    const at = [x + width / 2, y + height / 2], found = { x: round(x), y: round(y), front: null };
    let top = document.elementFromPoint(...at); // null out of the viewport
    for (let inner; top?.shadowRoot && (inner = top.shadowRoot.elementFromPoint(...at)) && inner !== top;) top = inner;
    if (!top) return found;
    const line = [];
    for (let node = top; node; node = up(node)) line.push(node);
    if (line.includes(element) || line.some(node => node.localName === 'label' && node.control === element)) return { ...found, front: true };
    // An ancestor at its centre covers nothing: the control is clipped, or lets the pointer through.
    for (let node = element; node; node = up(node)) if (node === top) return found;
    return { ...found, front: false, under: describe(top) };
  }) });
  let now = read();
  if (!still) return now;
  const drawn = () => new Promise(done => { requestAnimationFrame(() => requestAnimationFrame(done)); setTimeout(done, 100); }); // a page not drawn has no frames
  const running = () => document.getAnimations().some(one => one.playState === 'running' && one.effect?.getComputedTiming().endTime < Infinity);
  for (const until = performance.now() + still; ;) {
    await drawn();
    const next = read();
    if (JSON.stringify(now) === JSON.stringify(next) && !running()) return { ...next, unsettled: false };
    if (performance.now() > until) return { ...next, unsettled: true };
    now = next;
  }
};

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

const bornOf = page => page.evaluate(() => performance.timeOrigin); // another number for each document
const settled = (page, handles) => page.evaluate(READ, [handles, STILL]);

// The elements of the page's own document. A control inside a frame has another origin for its box, and from another site
// the page cannot even be asked about it: it is left out.
const handlesOf = (page, controls) => Promise.all(controls.map(async control => {
  try {
    const handle = await page.getByRef(control.ref).elementHandle({ timeout: 1000 });
    return page.frames().length === 1 || await handle.ownerFrame() === page.mainFrame() ? handle : null;
  } catch { return null; }
}));

// The controls that change while nobody touches the page, by role, name and occurrence.
async function restless(page, controls) {
  const handles = await handlesOf(page, controls), before = await page.evaluate(READ, [handles, 0]);
  await sleep(IDLE);
  const after = await page.evaluate(READ, [handles, 0]);
  return new Set(controls.filter((_, i) => !same(before.controls[i], after.controls[i])).map(keyOf));
}

// Two reads of the same elements as clues. `fresh[i]`: a new element took the role and name of the lost control i.
function clues(controls, before, after, { moving = new Set(), fresh = [], pressed = null } = {}) {
  const scrolled = after.scroll.map((value, i) => Math.round((value - before.scroll[i]) * 10) / 10);
  const found = { moved: [], covered: [], gone: [], replaced: [] }, shifts = new Map();
  let read = 0;
  controls.forEach((control, i) => {
    const was = before.controls[i], is = after.controls[i];
    if (!was || moving.has(keyOf(control))) return;
    read += 1;
    const mine = { ...named(control), ...(pressed === keyOf(control) ? { pressed: true } : {}) };
    if (!is) { found[fresh[i] ? 'replaced' : 'gone'].push(mine); return; }
    const by = [is.x - was.x, is.y - was.y].map(value => Math.round(value * 10) / 10);
    const follows = by.every((value, axis) => Math.abs(value + scrolled[axis]) < 1);
    if (!follows && by.some(value => Math.abs(value) >= 1)) {
      found.moved.push(mine);
      const key = by.join(), shift = shifts.get(key) || { by, count: 0, controls: [] };
      shift.count += 1;
      if (shift.controls.length < 3) shift.controls.push(mine);
      shifts.set(key, shift);
    }
    if (was.front === true && is.front === false) found.covered.push({ ...mine, under: is.under });
  });
  const counts = Object.fromEntries(Object.entries(found).filter(([, list]) => list.length).map(([kind, list]) => [kind, list.length]));
  return { read, counts, ...(scrolled.some(value => Math.abs(value) >= 1) ? { scrolled } : {}),
    ...(shifts.size ? { moved: [...shifts.values()].sort((a, b) => b.count - a.count).slice(0, SHOWN) } : {}),
    ...Object.fromEntries(['covered', 'gone', 'replaced'].filter(kind => found[kind].length).map(kind => [kind, found[kind].slice(0, SHOWN)])) };
}

// Holds the controls of one page and reads them right before the press. `finish()` reads them again after it.
// The press scrolls its control into view: that comes first, or it would read as a movement of all the others.
// `cost` receives the time: `ms` of the measure, `check` of the trial's own check, which the product would not have.
async function hold(page, controls, target, { controlsOf, moving, check = false, cost = {} }) {
  const timed = async (what, run) => {
    const from = Date.now();
    try { return await run(); } finally { cost[what] = (cost[what] || 0) + Date.now() - from; }
  };
  const [born, handles, before] = await timed('ms', async () => {
    const [born, handles] = await Promise.all([bornOf(page), handlesOf(page, controls)]);
    await page.getByRef(target.ref).scrollIntoViewIfNeeded({ timeout: 1000 }).catch(() => {});
    return [born, handles, await settled(page, handles)];
  });
  const boxes = check ? await timed('check', () => officialBoxes(page)) : null;
  const compare = async () => {
    if (await bornOf(page) !== born) return null; // another document, or the same loaded again: nothing to compare
    const after = await settled(page, handles);
    const lost = controls.filter((_, i) => before.controls[i] && !after.controls[i]);
    const fresh = lost.length ? await replacements(page, controls, handles, lost, controlsOf) : [];
    const found = clues(controls, before, after, { moving, fresh, pressed: keyOf(target) });
    const unsettled = before.unsettled || after.unsettled;
    return [after, { ...found, ...(unsettled ? { unsettled } : {}) }];
  };
  return async () => {
    const url = page.url(), result = await timed('ms', compare);
    if (!result) return null;
    const [after, found] = result;
    return { ...found, ...(check && page.url() === url
      ? { check: await timed('check', () => agreement(page, controls, handles, before, after, boxes)) } : {}) };
  };
}

// Which lost controls a new element stands for: one with the same role and name that is none of those held.
async function replacements(page, controls, handles, lost, controlsOf) {
  const alike = c => `${c.role}\0${c.name}`, wanted = new Set(lost.map(alike));
  const now = controlsOf(await page.ariaSnapshotJSON({ mode: 'ai' })).filter(c => wanted.has(alike(c)));
  const isNew = await page.evaluate(([held, seen]) => seen.map(element => !!element && !held.includes(element)), [handles, await handlesOf(page, now)]);
  const left = new Map();
  now.forEach((c, i) => { if (isNew[i]) left.set(alike(c), (left.get(alike(c)) || 0) + 1); });
  return controls.map(control => {
    const free = lost.includes(control) ? left.get(alike(control)) || 0 : 0;
    if (free) left.set(alike(control), free - 1);
    return free > 0;
  });
}

// --- the trial's own check (rule 2): Playwright's boxes, and its trial click, on the same press

async function officialBoxes(page) {
  const found = new Map();
  (function walk(nodes) {
    for (const node of nodes || []) if (node && typeof node === 'object') { if (node.ref && node.box) found.set(node.ref, node.box); walk(node.children); }
  })(await page.ariaSnapshotJSON({ mode: 'ai', boxes: true }));
  return found;
}

async function agreement(page, controls, handles, before, after, boxes) {
  const now = await officialBoxes(page), result = { boxes: 0, agree: 0, covered: 0, refused: 0 };
  controls.forEach((control, i) => {
    const [was, is, from, to] = [before.controls[i], after.controls[i], boxes.get(control.ref), now.get(control.ref)];
    if (!was || !is || !from || !to) return;
    result.boxes += 1;
    const near = axis => Math.abs(Math.round(is[axis]) - Math.round(was[axis]) - (Math.round(to[axis]) - Math.round(from[axis]))) <= 1;
    if (near('x') && near('y')) result.agree += 1;
  });
  for (const [i, is] of after.controls.entries()) {
    if (result.covered >= SHOWN || before.controls[i]?.front !== true || is?.front !== false) continue;
    result.covered += 1;
    const said = await handles[i].click({ trial: true, scroll: 'none', timeout: 500 }).then(() => '', error => error.message);
    if (/intercepts pointer events/.test(said)) result.refused += 1;
  }
  return result;
}

module.exports = { hold, restless, clues, keyOf };
