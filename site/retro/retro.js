// One requestAnimationFrame loop runs the page: Lenis advances first, then every scroll-driven part reads its
// own position and writes styles directly. No scroll listener, no CSS transition on a property the loop writes.
// index.html holds every word and both cuts of the circuit in their final state; this file only animates them.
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

/* ------------------------------------------------------------ the circuit: one signal through eight steps */

// 0.06–0.92  the signal runs the route, one leg per step; each leg eases into its station
// before and after, a little scroll to arrive and to leave
const WINDOW = [0.06, 0.92];

const stage = document.querySelector('[data-stage]');
if (stage) {
  const steps = [...stage.querySelectorAll('[data-steps] li')];
  const stepN = stage.querySelector('[data-step-n]');
  const stepName = stage.querySelector('[data-step-name]');
  const stepBody = stage.querySelector('[data-step-body]');
  const stepNote = stage.querySelector('[data-step-note]');
  const bars = [...stage.querySelectorAll('[data-bars] i')];
  const cuts = [...stage.querySelectorAll('[data-circuit]')].map((svg) => ({
    svg,
    trace: svg.querySelector('[data-trace]'),
    rider: svg.querySelector('[data-rider]'),
    stations: [...svg.querySelectorAll('[data-stn]')],
    marks: null, // where each station sits on the trace, 0 to 1; measured once the cut is on screen
    length: 0,
  }));

  // Nearest point of the trace to each station, by sampling: the route has corners, so no formula.
  const measure = (cut) => {
    cut.length = cut.trace.getTotalLength();
    const samples = 600;
    cut.marks = cut.stations.map((g) => {
      const { e: x, f: y } = g.transform.baseVal.consolidate().matrix;
      let best = 0;
      let bestD = Infinity;
      for (let i = 0; i <= samples; i++) {
        const pt = cut.trace.getPointAtLength((cut.length * i) / samples);
        const d = (pt.x - x) ** 2 + (pt.y - y) ** 2;
        if (d < bestD) { bestD = d; best = i / samples; }
      }
      return best;
    });
  };

  let last = -1;
  let shown = -1;
  let lit = -1;
  subscribers.add(() => {
    const rect = stage.getBoundingClientRect();
    const vh = window.innerHeight;
    if (rect.bottom < 0 || rect.top > vh) return;
    const p = clamp(-rect.top / Math.max(1, rect.height - vh));
    const cut = cuts.find((c) => c.svg.getBoundingClientRect().width > 0);
    if (!cut || (Math.abs(p - last) < 0.00005 && cut.marks)) return;
    last = p;
    if (!cut.marks) measure(cut);

    // legs: start → station 1 → … → station 8 → the end of the line
    const ends = [...cut.marks, 1];
    const u = range(p, ...WINDOW) * ends.length;
    const leg = Math.min(ends.length - 1, Math.floor(u));
    const from = leg === 0 ? 0 : ends[leg - 1];
    const k = from + (ends[leg] - from) * easeOutCubic(clamp(u - leg));

    cut.trace.style.strokeDashoffset = String(1 - k);
    const pt = cut.trace.getPointAtLength(cut.length * k);
    cut.rider.setAttribute('transform', `translate(${pt.x} ${pt.y})`);

    const on = cut.marks.filter((m) => k >= m - 0.002).length; // stations reached
    if (on !== lit) {
      lit = on;
      for (const c of cuts) c.stations.forEach((g, i) => g.classList.toggle('on', i < on));
      bars.forEach((bar, i) => bar.classList.toggle('on', i < on));
    }
    const step = clamp(leg, 0, steps.length - 1); // the step the signal is heading to
    if (step !== shown) {
      shown = step;
      stepN.textContent = String(step + 1).padStart(2, '0');
      stepName.textContent = steps[step].dataset.name;
      stepBody.textContent = steps[step].textContent;
      stepNote.textContent = steps[step].dataset.note;
    }
  });
}

/* ------------------------------------------------------------ the readout bar */

const hud = document.querySelector('[data-hud]');
if (hud) {
  let shownPct = -1;
  subscribers.add(() => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const pct = Math.round(clamp(window.scrollY / Math.max(1, max)) * 100);
    if (pct === shownPct) return;
    shownPct = pct;
    hud.textContent = String(pct).padStart(3, '0');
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
