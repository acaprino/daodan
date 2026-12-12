// One requestAnimationFrame loop runs the page: Lenis advances first, then every scroll-driven part reads its
// own position and writes styles directly. No scroll listener, no CSS transition on a property the loop writes.
// index.html holds every word of the page and its drawing in its final state; this file only animates them.
import Lenis from '../vendor/lenis.js';

window.__site = true; // tells the fallback in index.html that the scripts did start

const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
const range = (v, a, b) => clamp((v - a) / (b - a));
const easeOutCubic = (t) => 1 - (1 - t) ** 3;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ------------------------------------------------------------ the loop */

const subscribers = new Set();
// Smoothing is the only change to how the page scrolls, and reduced motion turns it off.
const lenis = reduced ? null : new Lenis({ lerp: 0.09, smoothWheel: true, wheelMultiplier: 0.9 });
function loop(time) {
  lenis?.raf(time);
  subscribers.forEach((fn) => fn());
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

for (const a of document.querySelectorAll('a[href^="#"]')) {
  a.addEventListener('click', (event) => {
    const target = document.querySelector(a.getAttribute('href'));
    if (!target || !lenis) return;
    event.preventDefault();
    lenis.scrollTo(target, { duration: 1.4, offset: -56 });
    target.focus?.({ preventScroll: true });
  });
}

/* ------------------------------------------------------------ the stage: one signal along the line */

// 0–0.10     the message holds beside the whole drawing
// 0.10–0.94  the signal runs the line, one leg per platform; each leg eases into its platform
// the last 0.10 of a leg: the platform lifts and lights
// All the time, unless motion is reduced: the platforms hover and a spark travels the line.
const WINDOW = [0.1, 0.94];
const RISE = 0.1;
const LIFT = 14;   // px a reached platform lifts
const HOVER = 4;   // px of hover either way
const SPARK_MS = 3200;

const stage = document.querySelector('[data-stage]');
if (stage) {
  const panels = [...stage.querySelectorAll('[data-panel]')];
  const tiles = [...stage.querySelectorAll('[data-tile]')];
  const trace = stage.querySelector('[data-trace]');
  const spark = stage.querySelector('[data-spark]');
  const line = trace.getPointAtLength ? [trace.getPointAtLength(0), trace.getPointAtLength(trace.getTotalLength())] : null;
  // where each platform sits on the line, 0 to 1; the last leg runs the line to its end
  const ends = [...tiles.map((tile) => Number(tile.dataset.at)), 1];
  const lift = tiles.map(() => 1);
  let last = -1;
  let shown = -1;
  let lit = -1;
  subscribers.add(() => {
    const rect = stage.getBoundingClientRect();
    const vh = window.innerHeight;
    if (rect.bottom < 0 || rect.top > vh) return;
    const p = clamp(-rect.top / Math.max(1, rect.height - vh));
    if (Math.abs(p - last) >= 0.00005) {
      last = p;
      const u = range(p, ...WINDOW) * ends.length;
      const leg = Math.min(ends.length - 1, Math.floor(u));
      const from = leg === 0 ? 0 : ends[leg - 1];
      const k = from + (ends[leg] - from) * easeOutCubic(clamp(u - leg));
      trace.style.strokeDashoffset = String(1 - k);
      tiles.forEach((_, i) => { lift[i] = easeOutCubic(range(k, ends[i] - RISE, ends[i])); });

      const on = tiles.filter((_, i) => k >= ends[i] - 0.002).length; // platforms reached
      if (on !== lit) {
        lit = on;
        tiles.forEach((tile, i) => tile.classList.toggle('on', i < on));
      }
      const step = p < WINDOW[0] ? 0 : Math.min(leg + 1, panels.length - 1); // the message, then the module the signal heads to
      if (step !== shown) {
        shown = step;
        panels.forEach((panel, i) => panel.classList.toggle('is-on', i === step));
      }
    } else if (reduced) return;

    const now = performance.now();
    tiles.forEach((tile, i) => {
      const hover = reduced ? 0 : Math.sin(now / 900 + i * 1.3) * HOVER;
      tile.style.transform = `translate3d(0, ${hover - lift[i] * LIFT}px, 0)`;
    });
    if (spark && line && !reduced) {
      const s = (now % SPARK_MS) / SPARK_MS;
      spark.setAttribute('cx', String(line[0].x + (line[1].x - line[0].x) * s));
      spark.setAttribute('cy', String(line[0].y + (line[1].y - line[0].y) * s));
    }
  });
}

/* ------------------------------------------------------------ reveals */

const io = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    entry.target.classList.add('is-in');
    io.unobserve(entry.target);
  }
}, { rootMargin: '0px 0px -8% 0px' });
for (const el of document.querySelectorAll('[data-reveal]')) io.observe(el);

/* ------------------------------------------------------------ the one action: copy the install command */

for (const root of document.querySelectorAll('[data-cta]')) {
  // Without scripts the control is a link to the install section of the repository; with them it is a button.
  const link = root.querySelector('[data-cta-button]');
  const button = document.createElement('button');
  button.type = 'button';
  button.className = link.className;
  link.querySelector('[data-cta-label]').textContent = root.dataset.copyLabel;
  button.append(...link.childNodes);
  link.replaceWith(button);
  const command = root.querySelector('[data-cta-command]');
  const status = root.querySelector('[data-cta-status]');
  let timer = 0;
  const show = (state, text) => {
    if (state) root.dataset.state = state;
    else delete root.dataset.state;
    status.textContent = text;
    clearTimeout(timer);
    if (state) timer = setTimeout(() => show('', ''), 5000);
  };
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(command.textContent);
      show('copied', root.dataset.copied);
    } catch {
      // No clipboard (an insecure origin, a refused permission): select the command so one keystroke copies it.
      const sel = getSelection();
      const r = document.createRange();
      r.selectNodeContents(command);
      sel.removeAllRanges();
      sel.addRange(r);
      show('error', root.dataset.failed);
    }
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
  new ResizeObserver(() => fit()).observe(parent);
}
