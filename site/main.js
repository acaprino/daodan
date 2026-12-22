// One requestAnimationFrame loop runs the page: Lenis advances first, then every scroll-driven part reads its
// own position and writes styles directly. No scroll listener, no CSS transition on a property the loop writes.
// index.html holds every word and every drawing in its final state; this file only animates them.
import Lenis from './vendor/lenis.js';

window.__site = true; // tells the fallback in index.html that the scripts did start

const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
const range = (v, a, b) => clamp((v - a) / (b - a));
const smoothstep = (t) => t * t * (3 - 2 * t);

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const NAV_H = 56;

/* ------------------------------------------------------------ the loop */

const subscribers = new Set();
let lenis = null;
let dirty = true;
let lastY = -1;
let layout = 0; // counts the times positions may have moved
const invalidate = () => { dirty = true; layout++; };

// Smoothing is the only change to how the page scrolls, and reduced motion turns it off.
if (!reduced) lenis = new Lenis({ lerp: 0.09, smoothWheel: true, wheelMultiplier: 0.9 });

function loop(time) {
  lenis?.raf(time);
  const y = window.scrollY;
  if (y !== lastY || dirty) {
    lastY = y;
    dirty = false;
    const vh = window.innerHeight;
    subscribers.forEach((fn) => fn(vh));
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
addEventListener('resize', invalidate);
new ResizeObserver(invalidate).observe(document.body); // fonts landing, a question opening: positions moved
document.fonts?.ready.then(invalidate);

// Native links handle reduced motion. The animated route also moves keyboard focus to the destination.
document.addEventListener('click', (e) => {
  if (!lenis || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const link = e.target.closest?.('a[href^="#"]');
  if (!link) return;
  const target = document.getElementById(link.hash.slice(1));
  if (!target) return;
  e.preventDefault();
  if (location.hash !== link.hash) history.pushState(null, '', link.hash);
  target.tabIndex = -1;
  target.focus({ preventScroll: true });
  lenis.scrollTo(target, { duration: 1.4 });
});

/* ------------------------------------------------------------ reveals */

if ('IntersectionObserver' in window && !reduced) {
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (!e.isIntersecting) continue;
        e.target.classList.add('is-in');
        io.unobserve(e.target); // once; it never replays on the way back up
      }
    },
    { rootMargin: '0px 0px -8% 0px' },
  );
  document.querySelectorAll('[data-reveal]').forEach((el) => io.observe(el));
} else {
  document.querySelectorAll('[data-reveal]').forEach((el) => el.classList.add('is-in'));
}

/* ------------------------------------------------------------ the module scenes
   Each drawing in index.html is in its final state. A part that moves carries data-beat="a b kind [dx dy]":
   between a and b of the scene's progress it comes in from an offset (in), travels (move, eased; pass, at a
   constant speed), travels and disappears inside something (enter), draws its line (draw) or lights (fade). Reduced motion leaves the final state alone. */

function beatsOf(scene) {
  return [...scene.querySelectorAll('[data-beat]')].map((el) => {
    const [a, b, kind, dx = 0, dy = 0] = el.dataset.beat.split(' ');
    return { el, a: +a, b: +b, kind, dx: +dx, dy: +dy, last: -1 };
  });
}

function paint(beat, p) {
  const t = range(p, beat.a, beat.b);
  if (t === beat.last) return;
  beat.last = t;
  const { el, kind } = beat;
  if (kind === 'fade') el.style.opacity = t.toFixed(3);
  else if (kind === 'draw') {
    el.firstElementChild.style.strokeDashoffset = (1 - smoothstep(t)).toFixed(4);
    el.style.opacity = t > 0 ? '1' : '0'; // a round cap would leave a dot at the start
  } else {
    const k = 1 - (kind === 'pass' ? t : smoothstep(t));
    el.setAttribute('transform', `translate(${(beat.dx * k).toFixed(2)} ${(beat.dy * k).toFixed(2)})`);
    if (kind === 'in') el.style.opacity = range(t, 0, 0.5).toFixed(3);
    if (kind === 'enter') el.style.opacity = (1 - range(t, 0.7, 1)).toFixed(3); // it goes inside and is gone
  }
}

if (!reduced) {
  for (const scene of document.querySelectorAll('[data-scene]')) {
    const beats = beatsOf(scene);
    subscribers.add((vh) => {
      const rect = scene.getBoundingClientRect();
      if (rect.bottom < -vh * 0.5 || rect.top > vh * 1.5) return;
      // 0 when the drawing's top edge is at 80% of the screen, 1 when it comes up under the bar:
      // about two thirds of a screen of travel, most of it with the whole drawing in view.
      const p = range(vh * 0.8 - rect.top, 0, vh * 0.8 - (NAV_H + 40));
      for (const beat of beats) paint(beat, p);
    });
  }
}

/* ------------------------------------------------------------ the bus
   One line from the hero's plate through the drawings to the proxy of the last one, after Janura's pipeline bus:
   its path is built from where the drawings stand and rebuilt when the layout moves, the scroll fills it, and each
   seam lights when the signal reaches it. Next to text it keeps to the page's side margins. */

const track = document.querySelector('[data-bus]');
if (track) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'bus__svg');
  svg.setAttribute('aria-hidden', 'true');
  svg.innerHTML = '<path class="bus__base"/><path class="bus__glow"/><path class="bus__active"/><g class="bus__pulse" opacity="0"><circle r="7.5"/><circle r="3"/></g>';
  track.prepend(svg);
  const [base, glow, active, pulse] = svg.children;
  const mark = (name) => track.querySelector(`[data-bus-at="${name}"]`);
  const scenes = [...track.querySelectorAll('[data-scene]')];
  const seams = [...track.querySelectorAll('[data-seam]')];
  const wide = matchMedia('(min-width: 960px)');
  const LEAD = 0.78; // the signal's head, as a share of the screen's height: where a drawing starts to move
  const WINDOW = 60; // a level run would pass in no scroll at all: it takes this much on each side of its height
  let built = -1;
  let total = 0;
  let samples = []; // { len, y, at }: the signal is len along the path when the lead line is at `at`
  let seamAt = [];

  function build() {
    built = layout;
    const o = track.getBoundingClientRect();
    const at = (el) => {
      const r = el.getBoundingClientRect();
      return { x: r.left - o.left + r.width / 2, y: r.top - o.top + r.height / 2, top: r.top - o.top, bottom: r.bottom - o.top };
    };
    const grid = scenes[0].parentElement;
    const left = (grid.getBoundingClientRect().left - o.left + parseFloat(getComputedStyle(grid).paddingLeft)) / 2;
    const right = track.clientWidth - left;
    const y = seams.map((s) => at(s).y);
    const end = at(mark('end'));
    let pts;
    if (wide.matches) {
      const s = at(mark('start'));
      const c = scenes.map((el) => at(el).x);
      const under = (i) => at(scenes[i].parentElement).bottom + 20; // below the drawing's grid, above what follows it
      pts = [[s.x, s.y], [right, s.y], [right, y[0]], [c[0], y[0]], // round the ledger and the problem
        [c[0], under(0)], [right, under(0)], [right, y[1]], [c[1], y[1]], // round the eight steps
        [c[1], under(1)], [left, under(1)], [left, y[2]], [c[2], y[2]], // round the tagline
        [c[2], y[3]], [end.x, y[3]], [end.x, end.y]];
    } else {
      const s = at(mark('start-narrow'));
      const turn = at(scenes[3]).top - 14;
      pts = [[s.x, s.y], [left, s.y], [left, turn], [end.x, turn], [end.x, end.y]];
    }
    pts = pts.filter((p, i) => !i || Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 1);
    // Fillet path: straight runs joined by a quarter turn at every corner.
    let d = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const [px, py] = pts[i - 1];
      const [x, yy] = pts[i];
      const [nx, ny] = pts[i + 1];
      const a = Math.hypot(x - px, yy - py);
      const b = Math.hypot(nx - x, ny - yy);
      const r = Math.min(28, a * 0.42, b * 0.42);
      d += `L${(x - ((x - px) / a) * r).toFixed(1)} ${(yy - ((yy - py) / a) * r).toFixed(1)}Q${x.toFixed(1)} ${yy.toFixed(1)} ${(x + ((nx - x) / b) * r).toFixed(1)} ${(yy + ((ny - yy) / b) * r).toFixed(1)}`;
    }
    d += `L${pts[pts.length - 1][0].toFixed(1)} ${pts[pts.length - 1][1].toFixed(1)}`;
    for (const path of [base, glow, active]) path.setAttribute('d', d);
    total = active.getTotalLength();
    active.style.strokeDasharray = glow.style.strokeDasharray = `${total} ${total}`;

    // Where the signal is for each height of the lead line: a table, read by binary search.
    const n = Math.ceil(total / 12);
    samples = [];
    for (let i = 0; i <= n; i++) {
      const len = (total * i) / n;
      const p = active.getPointAtLength(len);
      samples.push({ len, y: p.y, at: p.y });
    }
    for (let i = 0; i < samples.length; ) {
      let j = i;
      while (j + 1 < samples.length && Math.abs(samples[j + 1].y - samples[i].y) < 3) j++;
      if (j > i) {
        // The level run takes the window; the falls before and after it pass at twice the speed to make room.
        const Y = samples[i].y;
        for (let k = 0; k < samples.length; k++) {
          const sm = samples[k];
          if (k < i && sm.at > Y - 2 * WINDOW) sm.at = Y - 2 * WINDOW + (sm.at - (Y - 2 * WINDOW)) / 2;
          else if (k > j && sm.at < Y + 2 * WINDOW) sm.at = Y + WINDOW + (sm.at - Y) / 2;
          else if (k >= i && k <= j) sm.at = Y + ((k - i) / (j - i) - 0.5) * 2 * WINDOW;
        }
      }
      i = j + 1;
    }
    for (let i = 1; i < samples.length; i++) samples[i].at = Math.max(samples[i].at, samples[i - 1].at + 0.5);
    seamAt = y.map((sy) => (samples.find((sm) => sm.y >= sy - 2) ?? samples[n]).len);

    if (reduced) {
      active.style.strokeDashoffset = glow.style.strokeDashoffset = '0';
      seams.forEach((s) => s.classList.add('is-live'));
    }
  }

  function lengthAt(lead) {
    if (lead <= samples[0].at) return 0;
    if (lead >= samples[samples.length - 1].at) return total;
    let lo = 0;
    let hi = samples.length - 1;
    while (lo + 1 < hi) {
      const mid = (lo + hi) >> 1;
      if (samples[mid].at <= lead) lo = mid;
      else hi = mid;
    }
    const a = samples[lo];
    const b = samples[hi];
    return a.len + ((b.len - a.len) * (lead - a.at)) / Math.max(0.001, b.at - a.at);
  }

  subscribers.add((vh) => {
    if (built !== layout) build();
    if (!total || reduced) return;
    const len = lengthAt(vh * LEAD - track.getBoundingClientRect().top);
    active.style.strokeDashoffset = glow.style.strokeDashoffset = (total - len).toFixed(1);
    const moving = len > 4 && len < total - 4;
    pulse.setAttribute('opacity', moving ? '1' : '0');
    if (moving) {
      const p = active.getPointAtLength(len);
      pulse.setAttribute('transform', `translate(${p.x.toFixed(1)} ${p.y.toFixed(1)})`);
    }
    seams.forEach((s, i) => s.classList.toggle('is-live', len >= seamAt[i]));
  });
}

/* ------------------------------------------------------------ the one action: copy the install command */

for (const root of document.querySelectorAll('[data-cta]')) {
  // Without scripts the control is a link to the install section of the repository; with them it is a button.
  const link = root.querySelector('[data-cta-button]');
  const button = document.createElement('button');
  button.type = 'button';
  button.className = link.className;
  button.dataset.ctaButton = '';
  const label = link.querySelector('[data-cta-label]');
  label.textContent = root.dataset.copyLabel;
  button.append(...link.childNodes);
  link.replaceWith(button);
  const command = root.querySelector('[data-cta-command]');
  const status = root.querySelector('[data-cta-status]');
  let timer = 0;
  // The button says what happened, in the size it has, so the page stays still. The status says it to a screen reader.
  const show = (state) => {
    button.style.minWidth = state ? `${button.getBoundingClientRect().width}px` : '';
    if (state) root.dataset.state = state;
    else delete root.dataset.state;
    label.textContent = root.dataset[state ? `${state}Label` : 'copyLabel'];
    status.textContent = state ? root.dataset[state] : '';
    clearTimeout(timer);
    if (state) timer = setTimeout(() => show(''), 5000);
  };
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(command.textContent);
      show('copied');
    } catch {
      // No clipboard (an insecure origin, a refused permission): select the command so one keystroke copies it.
      const sel = getSelection();
      const r = document.createRange();
      r.selectNodeContents(command);
      sel.removeAllRanges();
      sel.addRange(r);
      show('failed');
    }
  });
}

/* ------------------------------------------------------------ tagline: words light as they cross the line */

const tagline = document.querySelector('[data-tagline]');
if (tagline && !reduced) {
  const text = tagline.querySelector('.tagline__text');
  const words = [];
  for (const line of tagline.querySelectorAll('.tagline__line')) {
    const parts = line.textContent.trim().split(/\s+/);
    line.textContent = '';
    parts.forEach((w, i) => {
      const span = document.createElement('span');
      span.textContent = w;
      words.push(span);
      line.append(span, i < parts.length - 1 ? ' ' : '');
    });
  }
  const SPREAD = 4; // how many words are mid-way at once
  subscribers.add((vh) => {
    const rect = text.getBoundingClientRect();
    if (rect.bottom < -vh || rect.top > 2 * vh) return;
    // 0 when the first line reaches 82% of the viewport, 1 when the last line reaches 48%.
    const p = range(vh * 0.82 - rect.top, 0, rect.height + vh * 0.34);
    const head = p * (words.length + SPREAD);
    for (let i = 0; i < words.length; i++) words[i].style.opacity = String(0.3 + 0.7 * smoothstep(range(head - i, 0, SPREAD)));
  });
}

/* ------------------------------------------------------------ the closing wordmark, fitted by measurement */

const wordmark = document.querySelector('[data-wordmark]');
if (wordmark) {
  const parent = wordmark.parentElement;
  const PROBE = 100;
  let fitted = 0;
  const fit = (force) => {
    // Only a change of width asks for a new fit: the fit itself changes the height, and must not call itself.
    if (force !== true && parent.clientWidth === fitted) return;
    fitted = parent.clientWidth;
    wordmark.style.fontSize = `${PROBE}px`;
    const cs = getComputedStyle(parent);
    const available = fitted - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    const natural = wordmark.offsetWidth;
    if (natural > 0) wordmark.style.fontSize = `${(PROBE * available) / natural}px`;
  };
  fit(true);
  document.fonts?.ready.then(() => fit(true));
  document.fonts?.addEventListener?.('loadingdone', () => fit(true)); // a face that lands later has other widths
  new ResizeObserver(() => fit()).observe(parent);
}
