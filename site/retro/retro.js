// index.html holds every word of the page and its drawings in their final state; this file only animates them.
// One requestAnimationFrame loop runs the hero drawing, and only while it is on screen in a shown tab. With reduced
// motion it does not run, and it stops if that setting turns on: the drawing keeps its finished state, the first trace lit.

// The fallback in index.html takes the class "js" away when this file has not run within 4s; arriving later, put it back.
const late = !document.documentElement.classList.contains('js');
if (late) document.documentElement.classList.add('nointro'); // the headline is already read: do not play its entrance again
document.documentElement.classList.add('js');

/* ------------------------------------------------------------ the hero drawing: a finding traced to its file */

// Motion tokens of the hero. Durations in ms; curves are functions of t in 0–1.
const easeOut = (t) => 1 - (1 - t) ** 4;                                       // entering, landing (quart)
const easeInOut = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);   // one hop between two nodes (cubic)
const clamp01 = (t) => Math.min(1, Math.max(0, t));

/* Opening, ms after the drawing first comes into view (once a visit, and not before the headline's full stop lands: see retro.css)
 *    0  the repository tiles rise into place, one diagonal after another, 45ms apart (420ms each)
 *  380  the map layer lifts off the repository to its height (520ms); from 620 its edges draw (480ms)
 *  760  the review layer lifts off the map to its height (520ms)
 * 1180  the finding lands on the review layer (420ms); after the opening the stack stands still
 * 1800  the first trace starts, after a 200ms rest on the landed finding
 */
const OPEN = { map: 380, edges: 620, review: 760, finding: 1180, trace: 1800 };
const OPENING = { tileRise: 18, tileGap: 45, tileMs: 420, layerMs: 520, layerFade: 200, edgeMs: 480, findingDrop: 22, findingMs: 420 };

/* A trace, ms after it starts; n is the number of segments of the route (3 or 4)
 *    0  the finding flashes: it is the one being traced (180ms)
 *  180  the pulse leaves the finding and hops corner to corner, 300ms a hop, eased in and out: it speeds up between
 *       two nodes and stops on each, a short trail behind it and the line drawn where it has been.
 *       Each map node lights as the pulse stops on it, with a small ring on the map.
 *    A  (180 + n·300) the pulse sinks into the file (220ms): the tile lights and bumps 8px (140 up, 360 down),
 *       one ring and its echo 130ms later cross the repository, the readout decodes the file's path and line (460ms)
 * A+2200 the line, the nodes and the tile go out together (320ms, shorter than they came)
 * A+2520 a 320ms rest on the bare drawing, then the next trace
 */
const TRACE = { flashMs: 180, hopMs: 300, trailMs: 110, landMs: 220, hold: 2200, fadeMs: 320, rest: 320, bump: 8, bumpUp: 140, bumpDown: 360, decodeMs: 460 };
const RING = { ms: 700, ratio: 0.577, hop: [20, 0.5], land: [60, 1], echo: [38, 0.6, 130] }; // radius, opacity, delay; a circle on the ground seen in this projection
const PACKET = { r: 5, px: 3.5 }; // radius in drawing units, and never under this many pixels on screen

const motion = matchMedia('(prefers-reduced-motion: reduce)');

// Match the main page's wheel response. Touch, keys and fragment links stay native.
const WHEEL = { lerp: 0.09, wheelMultiplier: 0.9, smoothWheel: true, autoRaf: true };
const smoothWheel = matchMedia('(any-pointer: fine) and (prefers-reduced-motion: no-preference)');
let lenis = null;
async function syncWheel() {
  if (!smoothWheel.matches) {
    lenis?.destroy();
    lenis = null;
    return;
  }
  try {
    const { default: Lenis } = await import('../vendor/lenis.js');
    if (smoothWheel.matches) lenis ??= new Lenis(WHEEL);
  } catch {
    // The browser still scrolls normally if the optional module is unavailable.
  }
}
smoothWheel.addEventListener('change', syncWheel);
syncWheel();

// Stop any remaining wheel inertia before the browser moves to another position.
const interruptWheel = () => { if (lenis?.isScrolling === 'smooth') lenis.reset(); };
addEventListener('keydown', (event) => {
  if (['Tab', ' ', 'ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End'].includes(event.key)) interruptWheel();
});
addEventListener('click', (event) => {
  if (event.target.closest?.('a[href^="#"]')) interruptWheel();
});

const stage = document.querySelector('[data-scene]');
if (stage && !motion.matches) animate(stage);

function animate(scene) {
  const gap = Number(scene.dataset.gap);
  const parse = (el) => el.dataset.pts.split(' ').map((p) => p.split(',').map(Number));
  const layers = [...scene.querySelectorAll('[data-layer]')];
  const fx = [...scene.querySelectorAll('[data-fx]')]; // effects under the map (0) and over it (1)
  const trails = fx.map((g) => g.querySelector('[data-trail]'));
  const ripples = fx.flatMap((g, layer) => [...g.querySelectorAll('[data-ripple]')].map((el) => ({ el, layer, start: -1, x: 0, y: 0, r: 0, a: 0 })));
  const packet = scene.querySelector('[data-packet]');
  const tiles = [...scene.querySelectorAll('.tile[data-tile]')].map((el) => ({ el, wave: Number(el.dataset.wave) }));
  const edges = [...scene.querySelectorAll('[data-edge]')];
  const posts = [...scene.querySelectorAll('.post[data-pts]')].map((el) => ({ el, pts: parse(el) }));
  const finding = scene.querySelector('[data-finding]');
  const routes = [...scene.querySelectorAll('[data-route]')].map((el) => ({
    el, drop: scene.querySelector(`[data-drop="${el.dataset.route}"]`), pts: parse(el), file: el.dataset.file,
    hops: el.dataset.hops.split(',').map((key) => scene.querySelector(`.node[data-node="${key}"]`)),
    tile: scene.querySelector(`.tile[data-tile="${el.dataset.tile}"]`),
  }));
  const readouts = [...document.querySelectorAll('[data-readout]')];
  const readoutText = document.querySelector('[data-readout-text]');
  const count = document.querySelector('[data-route-n]');

  // The finished drawing, to put back if reduced motion turns on; then start from the collapsed state.
  const finished = {
    lit: [...scene.querySelectorAll('.is-on')],
    d: [...scene.querySelectorAll('[data-pts], [data-drop]')].map((el) => [el, el.getAttribute('d')]),
    text: readouts[0]?.textContent ?? '',
  };
  finished.lit.forEach((el) => el.classList.remove('is-on'));

  // Where each layer is now: how far it sits from its place, in px, during the opening. The drawing
  // does not follow the pointer: it stands still under it, as something to rely on.
  const offset = [0, 0, 0];
  const shift = (l) => [0, offset[l]];
  const place = (pts) => pts.map(([x, y, l]) => { const [dx, dy] = shift(l); return [x + dx, y + dy]; });
  const d = (ps) => (ps.length < 2 ? '' : 'M' + ps.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join(' L'));

  // A place on a route is a number p: the segment it is on (whole part) and how far along it (fraction).
  const at = (ps, p) => {
    const i = Math.min(Math.floor(p), ps.length - 2);
    const f = p - i;
    return [ps[i][0] + (ps[i + 1][0] - ps[i][0]) * f, ps[i][1] + (ps[i + 1][1] - ps[i][1]) * f];
  };
  const between = (ps, a, b) => {
    if (b <= a) return [];
    const out = [at(ps, a)];
    for (let k = Math.floor(a) + 1; k < b; k++) out.push(ps[k]);
    out.push(at(ps, b));
    return out;
  };
  // Draws the part from a to b of a route: over the map up to the last node, under it on the drop to the file.
  const draw = (over, under, ps, a, b) => {
    const m = ps.length - 2;
    over.setAttribute('d', d(between(ps, a, Math.min(b, m))));
    under.setAttribute('d', d(between(ps, Math.max(a, m), b)));
  };
  // Where the pulse is, x ms after it left the finding, on a route of n segments.
  const where = (n, x) => {
    if (x <= 0) return 0;
    const i = Math.floor(x / TRACE.hopMs);
    return i >= n ? n : i + easeInOut((x - i * TRACE.hopMs) / TRACE.hopMs);
  };
  const bumpAt = (x) => {
    if (x <= 0) return 0;
    if (x < TRACE.bumpUp) return easeOut(x / TRACE.bumpUp) * TRACE.bump;
    return (1 - easeInOut(clamp01((x - TRACE.bumpUp) / TRACE.bumpDown))) * TRACE.bump;
  };
  const ring = (now, [x, y, layer], [r, a, delay = 0]) => {
    const pool = ripples.filter((p) => p.layer === layer);
    const it = pool.find((p) => p.start < 0) ?? pool.reduce((p, q) => (p.start < q.start ? p : q));
    Object.assign(it, { start: now + delay, x, y, r, a });
  };
  const GLYPHS = '01/_.:#abcdef';
  const decode = (text, t) => [...text].map((ch, i) => (i / text.length < t || ch === '/' ? ch : GLYPHS[(i * 7 + Math.floor(t * 40)) % GLYPHS.length])).join('');
  const show = (text) => readouts.forEach((el) => { el.textContent = text; });

  let born = 0;       // when the opening started
  let opened = false; // the opening has written its last frame
  let index = -1;     // the route being traced
  let started = 0;    // when that trace started
  let passed = 0;     // corners of the route the pulse has reached
  let arrived = false;
  let out = false;    // the trace is going out
  let bumped = false;
  let shown = finished.text;
  let packetLayer = 1;
  let packetR = PACKET.r;
  let visible = false;
  let stopped = false;
  let paused = 0;
  let frame = 0;

  const opening = (t) => {
    for (const { el, wave: w } of tiles) {
      const k = easeOut(clamp01((t - w * OPENING.tileGap) / OPENING.tileMs));
      el.style.opacity = String(k);
      el.style.transform = `translate(0px, ${((1 - k) * OPENING.tileRise).toFixed(2)}px)`;
    }
    const fade = [1, clamp01((t - OPEN.map) / OPENING.layerFade), clamp01((t - OPEN.review) / OPENING.layerFade)];
    layers.forEach((g, l) => { g.style.opacity = String(fade[l]); });
    posts.forEach(({ el }) => { el.style.opacity = String(fade[2]); });
    edges.forEach((e) => { e.style.strokeDashoffset = String(1 - easeOut(clamp01((t - OPEN.edges) / OPENING.edgeMs))); });
    const land = clamp01((t - OPEN.finding) / OPENING.findingMs);
    finding.style.transform = `translate(0px, ${(-(1 - easeOut(land)) * OPENING.findingDrop).toFixed(2)}px)`;
    finding.style.opacity = String(clamp01(land * 3));
  };

  const begin = (now, route) => {
    if (route) {
      route.el.style.opacity = route.drop.style.opacity = '0';
      route.tile.style.transform = '';
      // a slow frame can skip the moment the route goes out: put it out here too, so nothing stays lit
      route.hops.forEach((el) => el.classList.remove('is-on'));
      route.tile.classList.remove('is-on');
    }
    index = (index + 1) % routes.length;
    started = now;
    passed = 0;
    arrived = out = bumped = false;
    finding.classList.add('is-hot');
    scene.dispatchEvent(new Event('trace')); // the foil on the finding turns with each trace
    const scale = scene.getBoundingClientRect().width / scene.viewBox.baseVal.width;
    packetR = Math.max(PACKET.r, PACKET.px / (scale || 1));
  };

  const trace = (now) => {
    let route = routes[index];
    const ends = (r) => TRACE.flashMs + (r.pts.length - 1) * TRACE.hopMs + TRACE.hold + TRACE.fadeMs + TRACE.rest;
    if (!route || now - started >= ends(route)) { begin(now, route); route = routes[index]; }
    const tt = now - started;
    const n = route.pts.length - 1;
    const arrive = TRACE.flashMs + n * TRACE.hopMs;
    if (tt >= TRACE.flashMs) finding.classList.remove('is-hot');

    const ps = place(route.pts);
    const lift = bumpAt(tt - arrive);
    ps[n][1] -= lift; // the line ends on the tile as it bumps
    const head = where(n, tt - TRACE.flashMs);
    const tail = where(n, tt - TRACE.flashMs - TRACE.trailMs);
    draw(route.el, route.drop, ps, 0, head);
    route.el.style.opacity = route.drop.style.opacity = String(tt < TRACE.flashMs ? 0 : 1 - clamp01((tt - arrive - TRACE.hold) / TRACE.fadeMs));
    if (tt < arrive + TRACE.trailMs + 50) draw(trails[1], trails[0], ps, tail, head);

    // the pulse: over the map until it leaves the last node, then under it
    const layer = head > n - 1 ? 0 : 1;
    if (layer !== packetLayer) { fx[layer].append(packet); packetLayer = layer; }
    if (tt < arrive + TRACE.landMs + 50) {
      const [px, py] = at(ps, head);
      packet.setAttribute('cx', px.toFixed(1));
      packet.setAttribute('cy', py.toFixed(1));
      const sink = clamp01((tt - arrive) / TRACE.landMs);
      packet.setAttribute('r', tt < TRACE.flashMs ? '0' : (packetR * (1 - easeOut(sink))).toFixed(2));
    }

    // corners 1 … n-1 are map nodes; corner n is the file
    while (passed < Math.floor(head)) {
      passed += 1;
      if (passed < n) {
        route.hops[passed - 1].classList.add('is-on');
        ring(now, route.pts[passed], RING.hop);
      } else {
        arrived = true;
        route.tile.classList.add('is-on');
        ring(now, route.pts[n], RING.land);
        ring(now, route.pts[n], RING.echo);
        if (count) count.textContent = String(index + 1).padStart(2, '0');
        if (readoutText) readoutText.textContent = route.file;
      }
    }
    if (arrived && !bumped) {
      route.tile.style.transform = `translate(0px, ${(-lift).toFixed(2)}px)`;
      bumped = tt - arrive > TRACE.bumpUp + TRACE.bumpDown;
    }
    if (arrived) {
      const text = decode(route.file, clamp01((tt - arrive) / TRACE.decodeMs));
      if (text !== shown) show((shown = text));
    }
    if (!out && tt >= arrive + TRACE.hold) {
      out = true;
      route.hops.forEach((el) => el.classList.remove('is-on'));
      route.tile.classList.remove('is-on');
    }
  };

  // the rings: each grows from its point and fades, on its layer
  const rings = (now) => {
    for (const r of ripples) {
      if (r.start < 0 || now < r.start) continue;
      const k = (now - r.start) / RING.ms;
      if (k >= 1) { r.start = -1; r.el.style.opacity = '0'; continue; }
      const [dx, dy] = shift(r.layer);
      const e = easeOut(k);
      r.el.setAttribute('cx', (r.x + dx).toFixed(1));
      r.el.setAttribute('cy', (r.y + dy).toFixed(1));
      r.el.setAttribute('rx', (e * r.r).toFixed(1));
      r.el.setAttribute('ry', (e * r.r * RING.ratio).toFixed(1));
      r.el.style.opacity = String((1 - k) * r.a);
    }
  };

  const tick = (now) => {
    frame = 0;
    if (!visible || stopped) return;
    if (!born) {
      if (late) born = now - OPEN.trace; // arriving late, the drawing is already standing: skip the opening
      else {
        // the headline leads: the drawing opens as its full stop lands, on the clock of the headline's own animation
        const stop = document.getAnimations().find((a) => a.animationName === 'stop');
        if (stop && stop.startTime === null) { frame = requestAnimationFrame(tick); return; } // held for the font
        born = stop ? Math.max(now, stop.startTime + stop.effect.getTiming().delay) : now;
      }
    }
    const t = now - born;
    if (!opened) {
      opening(t);
      opened = t >= OPEN.trace;
    }
    // each layer lifts off the one below, then stands still: the drawing is something to rely on
    const up1 = easeOut(clamp01((t - OPEN.map) / OPENING.layerMs));
    const up2 = easeOut(clamp01((t - OPEN.review) / OPENING.layerMs));
    offset[1] = (1 - up1) * gap;
    offset[2] = (1 - up2) * gap + (1 - up1) * gap;
    layers.forEach((g, l) => {
      const [dx, dy] = shift(l);
      g.style.transform = `translate(${dx.toFixed(2)}px, ${dy.toFixed(2)}px)`;
    });
    posts.forEach(({ el, pts }) => el.setAttribute('d', d(place(pts))));
    if (t >= OPEN.trace) trace(now);
    rings(now);
    if (!('ready' in scene.dataset)) scene.dataset.ready = ''; // shown only once this frame has collapsed it
    frame = requestAnimationFrame(tick);
  };

  // Off screen, in a hidden tab or held by its button, the clocks stop: nothing jumps ahead when it moves again.
  let inView = false;
  let held = false;
  const run = () => {
    if (stopped) return;
    const now = performance.now();
    const next = inView && !document.hidden && !held;
    if (next === visible) return;
    visible = next;
    scene.dispatchEvent(new CustomEvent('running', { detail: visible })); // the foils flow while the drawing runs
    if (!visible) { paused = now; return; }
    if (paused && born) {
      const gone = now - paused;
      born += gone;
      started += gone;
      ripples.forEach((r) => { if (r.start >= 0) r.start += gone; });
    }
    paused = 0;
    if (!frame) frame = requestAnimationFrame(tick);
  };
  new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; run(); }).observe(scene.closest('.hero') ?? scene);
  document.addEventListener('visibilitychange', run);

  // The pause button (WCAG 2.2.2): the drawing moves on its own for more than 5s, so the person can stop it.
  const hold = document.querySelector('[data-hold]');
  if (hold) {
    hold.hidden = false;
    hold.addEventListener('click', () => {
      held = !held;
      hold.setAttribute('aria-pressed', String(held));
      run();
    });
  }

  // Reduced motion turned on during the visit: stop, and put the finished drawing back.
  motion.addEventListener('change', () => {
    if (!motion.matches || stopped) return;
    stopped = true;
    cancelAnimationFrame(frame);
    scene.dispatchEvent(new CustomEvent('running', { detail: false }));
    scene.querySelectorAll('[style]').forEach((el) => el.removeAttribute('style'));
    scene.querySelectorAll('.is-on, .is-hot').forEach((el) => el.classList.remove('is-on', 'is-hot'));
    finished.lit.forEach((el) => el.classList.add('is-on'));
    finished.d.forEach(([el, path]) => el.setAttribute('d', path));
    trails.forEach((el) => el.removeAttribute('d'));
    packet.setAttribute('r', '0');
    ripples.forEach((r) => { r.el.setAttribute('rx', '0'); r.el.setAttribute('ry', '0'); });
    show(finished.text);
    if (readoutText) readoutText.textContent = finished.text;
    if (count) count.textContent = '01';
    if (hold) hold.hidden = true;
    delete scene.dataset.ready;
  });
}

/* ------------------------------------------------------------ set up: one step open, its command in the terminal */

for (const root of document.querySelectorAll('[data-setup]')) {
  const steps = [...root.querySelectorAll('[data-step]')];
  const lines = [...root.querySelectorAll('[data-line]')];
  const show = (index) => {
    steps.forEach((step, i) => {
      step.classList.toggle('is-on', i === index);
      step.querySelector('.step__btn').setAttribute('aria-pressed', String(i === index)); // one of three is chosen
    });
    lines.forEach((line, i) => line.classList.toggle('is-on', i === index));
  };
  steps.forEach((step, i) => {
    // The heading becomes the control; a click anywhere on the row opens it too.
    const heading = step.querySelector('h3');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'step__btn';
    button.append(...heading.childNodes);
    heading.append(button);
    step.addEventListener('click', () => show(i));
  });
  show(0);
}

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
    // emptied first, so the same message is announced again on a second copy
    status.textContent = '';
    if (text) requestAnimationFrame(() => { status.textContent = text; });
    clearTimeout(timer);
    // the confirmation goes after 5s; the error stays, with its instruction, until the next press
    if (state === 'copied') timer = setTimeout(() => show('', ''), 5000);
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

// Three shaders, drawn with the Shaders library (vendor/shaders.js, MIT) where WebGPU runs: the living field of the
// hero, the holographic top of the finding in its drawing, and the foil seal beside the name at the foot. Each has a CSS
// look under it that stays where the browser has no WebGPU adapter, saves data, has scripts off or the GPU fails for
// good. The library (about 880 KB compressed) is fetched once for all three, and they share one GPU device.
// A graph that draws itself on the drawing's own isometric axes (edges at 30°, upright and at -30°), one step at a
// time: at each step the nodes one hop further out light up, round, with a small ring, and the edges to them draw
// from the nearer end. The newest part is fluorescent, settling to white until the next cycle. The pointer
// takes over the same lattice until the last branch it lit fades.
// Each spark stays where the pointer passed. Its z is the distance travelled in lattice steps.
const spark = { default: { x: 0, y: 0, z: -1 }, transform: (v) => v };
const orthoGraph = (lib) => lib.defineShader({
  name: 'IsoGraph',
  animatedTime: { speed: 'speed' },
  props: {
    glow: { default: '#6ff6ff', transform: lib.transformColor },
    line: { default: '#ffffff', transform: lib.transformColor },
    center: { default: { x: 0.75, y: 0.35 }, transform: lib.transformPosition },
    // The name "pointer" enables the library's own mouse tracking, even while paused.
    spotCenter: { default: { x: 0.75, y: 0.35 }, transform: lib.transformPosition },
    spot: { default: 0 },
    waveOpacity: { default: 1 },
    spark0: spark, spark1: spark, spark2: spark, spark3: spark,
    spotRadius: { default: 0.48 }, // share of hero height
    kicker: { default: { x: 0.15, y: 0.08 }, transform: lib.transformPosition },
    title: { default: { x: 0.6, y: 0.4 }, transform: lib.transformPosition },
    rowTop: { default: 0.68 },
    density: { default: 12 },    // lattice rows down the height
    links: { default: 0.45 },    // share of lattice edges that are drawn
    stepTime: { default: 0.5 },  // seconds a hop
    extent: { default: 13 },     // hops it grows before vanishing
    rest: { default: 0.14 },     // opacity of what the front has passed
    lineWidth: { default: 0.6 }, // edge half-width in pixels
    nodeSize: { default: 3.2 },  // node radius in pixels
    period: { default: 10 },     // seconds from one graph to the next
    speed: { default: 1 },
  },
  paint: lib.wgsl`
    let ps = viewport.y / density;
    let p = vec2f(uv.x * aspect, uv.y) * density;
    let sp = vec2f(center.x * aspect, center.y) * density;
    let si = round(sp.x / 0.8660254);
    let sj = round(sp.y - 0.5 * si);
    // The opening WebP frames show the first wave at 1.65 seconds.
    let elapsed = time + 1.65;
    let cyc = floor(elapsed / period);
    let tc = elapsed - cyc * period;
    let fade = waveOpacity * (1.0 - smoothstep(period - 1.5, period, tc));
    let k = vec3f(12.9898, 78.233, 37.719);
    let fi = p.x / 0.8660254;
    let fj = p.y - 0.5 * fi;
    let ci = floor(fi);
    let cj = floor(fj);
    let lw = lineWidth / ps;
    let nr = nodeSize / ps;
    let drawT = 0.7 * stepTime;
    let glowT = 2.0 * stepTime;
    let cs = cyc;
    var aMax = 0.0;
    var hMax = 0.0;
    var coverage = 0.0;
    var fromNode = vec2f(0.0);
    var toNode = vec2f(0.0);
    var along = 0.0;
    for (var a = 0; a < 2; a++) {
      for (var b = 0; b < 2; b++) {
        let ni = ci + f32(a);
        let nj = cj + f32(b);
        let np = vec2f(0.8660254 * ni, 0.5 * ni + nj);
        let dn = (abs(ni - si) + abs(nj - sj) + abs(ni - si + nj - sj)) * 0.5;
        var deg = 0.0;
        for (var d = 0; d < 3; d++) {
          var e = vec2f(1.0, 0.0);
          if (d == 1) { e = vec2f(0.0, 1.0); }
          if (d == 2) { e = vec2f(1.0, -1.0); }
          let on = step(fract(sin(dot(vec3f(ni * 3.0 + f32(d), nj, cs), k)) * 43758.5453), links);
          deg = deg + on;
          let mi = ni + e.x;
          let mj = nj + e.y;
          let dm = (abs(mi - si) + abs(mj - sj) + abs(mi - si + mj - sj)) * 0.5;
          let mp = vec2f(0.8660254 * mi, 0.5 * mi + mj);
          let ev = mp - np;
          let t = clamp(dot(p - np, ev) / dot(ev, ev), 0.0, 1.0);
          let dist = length(p - np - ev * t);
          let cov = on * (1.0 - smoothstep(lw * 0.5, lw * 1.5, dist));
          let near = min(dn, dm);
          let sAlong = select(t, 1.0 - t, dm < dn);
          let reach = 1.0 - smoothstep(extent - 2.0, extent, near);
          let t0 = near * stepTime;
          let prog = smoothstep(0.0, 1.0, clamp((tc - t0) / drawT, 0.0, 1.0));
          let shown = step(sAlong, prog) * step(0.0, tc - t0) * reach;
          let age = tc - (t0 + sAlong * drawT);
          let head = 1.0 - smoothstep(0.0, glowT, age);
          let alWave = cov * shown * mix(rest, 1.0, head) * fade;
          if (alWave > aMax) { aMax = alWave; hMax = head; }
          if (cov > coverage) {
            coverage = cov;
            fromNode = np;
            toNode = mp;
            along = t;
          }
        }
        // incoming edges, for whether the node exists
        deg = deg + step(fract(sin(dot(vec3f((ni - 1.0) * 3.0, nj, cs), k)) * 43758.5453), links);
        deg = deg + step(fract(sin(dot(vec3f(ni * 3.0 + 1.0, nj - 1.0, cs), k)) * 43758.5453), links);
        deg = deg + step(fract(sin(dot(vec3f((ni - 1.0) * 3.0 + 2.0, nj + 1.0, cs), k)) * 43758.5453), links);
        let hasNode = step(0.5, deg);
        let nReach = 1.0 - smoothstep(extent - 2.0, extent, dn);
        let lit = dn * stepTime;
        let nAge = tc - lit;
        let nOn = hasNode * step(0.0, nAge) * nReach * fade;
        let r = length(p - np);
        let pop = smoothstep(0.0, 0.18, nAge);
        let disc = 1.0 - smoothstep(nr * pop - 1.0 / ps, nr * pop, r);
        let fullDisc = 1.0 - smoothstep(nr - 1.0 / ps, nr, r);
        let nHead = 1.0 - smoothstep(0.0, glowT * 1.5, nAge);
        let anWave = nOn * disc * mix(rest * 2.0, 1.0, nHead);
        if (anWave > aMax) { aMax = anWave; hMax = nHead; }
        let ringR = nr + clamp(nAge, 0.0, 0.65) * 14.0 / ps;
        let ring = nOn * (1.0 - smoothstep(0.0, 1.4 / ps, abs(r - ringR))) * (1.0 - smoothstep(0.0, 0.65, nAge)) * 0.75;
        if (ring > aMax) { aMax = ring; hMax = 1.0; }
        let rim = 1.0 - smoothstep(0.0, 1.3 / ps, abs(r - (nr + 3.5 / ps)));
        let node = hasNode * max(fullDisc, rim * 0.6);
        if (node > coverage) {
          coverage = node;
          fromNode = np;
          toNode = np;
          along = 0.0;
        }
      }
    }
    if (spot > 0.0 && coverage > 0.0) {
      // Light reaches a junction first, then draws each branch from the nearer end.
      let x = vec4f(spark0.x, spark1.x, spark2.x, spark3.x) * aspect * density;
      let y = vec4f(spark0.y, spark1.y, spark2.y, spark3.y) * density;
      let front = vec4f(spark0.z, spark1.z, spark2.z, spark3.z);
      let dx = x - fromNode.x;
      let dy = y - fromNode.y;
      let ex = x - toNode.x;
      let ey = y - toNode.y;
      let path = min(sqrt(dx * dx + dy * dy) + along, sqrt(ex * ex + ey * ey) + (1.0 - along));
      let age = front - path;
      let reach = min(spotRadius, 0.65 * aspect) * density;
      let strength = 1.0 - smoothstep(vec4f(0.25 * reach), vec4f(reach), path);
      let light = strength * smoothstep(vec4f(-0.2), vec4f(0.0), age) * (1.0 - smoothstep(vec4f(0.35), vec4f(4.0), age));
      let tip = length(p - vec2f(spotCenter.x * aspect, spotCenter.y) * density);
      let contact = smoothstep(0.7, 1.0, spot) * (1.0 - smoothstep(0.25, 1.4, tip));
      let lit = max(contact, max(max(light.x, light.y), max(light.z, light.w)));
      aMax = max(aMax, coverage * lit);
      hMax = max(hMax * waveOpacity, lit);
    }
    let c = mix(line.rgb, glow.rgb, hMax);
    // Keep the graph visible through the type, with less light behind small labels.
    let label = (1.0 - smoothstep(kicker.x, kicker.x + 0.06, uv.x)) * (1.0 - smoothstep(kicker.y, kicker.y + 0.06, uv.y));
    let heading = smoothstep(title.y - 0.08, title.y, uv.y) * (1.0 - smoothstep(title.x, title.x + 0.06, uv.x));
    let details = max(label, smoothstep(rowTop - 0.06, rowTop, uv.y));
    let quiet = max(0.78 * heading, 0.89 * details);
    return vec4f(c, aMax * (1.0 - quiet));
  `,
});

let shaders = null;
const loadShaders = () => (shaders ??= (async () => {
  if (!navigator.gpu || navigator.connection?.saveData) return null;
  if (!(await navigator.gpu.requestAdapter())) return null; // a GPU on the blocklist, a headless browser: no download
  const lib = await import('../vendor/shaders.js');
  const gpu = await lib.createSharedDevice();
  return gpu ? { createShader: lib.createShader, gpu, components: [orthoGraph(lib)] } : null;
})().catch(() => null));

// Draws layers in a canvas (class cls) inside host. Returns run(on): the loop runs or stops on its last frame, and
// set(id, props), or null where it cannot draw. onDrop runs if the GPU later fails for good, so the caller can put its
// CSS look back.
async function shade(host, layers, cls, onDrop) {
  const lib = await loadShaders();
  if (!lib) return null;
  const canvas = document.createElement('canvas');
  canvas.className = cls;
  host.prepend(canvas);
  let shader = null;
  let ready;
  const isReady = new Promise((r) => { ready = r; });
  let live = false;
  const drop = () => { shader?.destroy(); shader = null; canvas.remove(); host.classList.remove('is-live'); ready(); if (live) onDrop?.(); };
  // the library also reports a device loss it recovers from on its own: only a failure for good takes the shader away
  const failed = () => { if (!shader || shader.getFailureReason()) drop(); };
  try {
    shader = await lib.createShader(canvas, { components: layers }, { gpu: lib.gpu, components: lib.components, disableTelemetry: true /* else 5% of visits report to shaders.com */, onReady: () => ready(), onError: failed });
  } catch {
    drop();
  }
  await isReady;
  if (!shader || !canvas.isConnected) { shader?.destroy(); shader = null; return null; }
  live = true;
  host.classList.add('is-live');
  let running = true;
  // a stopped canvas is not redrawn when it changes size: draw two frames, then stop again
  let redraw = 0;
  const still = () => { cancelAnimationFrame(redraw); redraw = requestAnimationFrame(() => { redraw = requestAnimationFrame(() => { if (!running) shader?.pause(); }); }); };
  new ResizeObserver(() => { if (!running && shader) { shader.resume(); still(); } }).observe(host);
  const run = (on) => {
    if (!shader) return;
    running = on && !motion.matches;
    shader.resume();
    if (!running) still(); // the frame in hand is drawn, then the loop stops
  };
  const set = (id, props) => shader?.update(id, props);
  return { run, set };
}

// The seal: fetched when it comes near the screen. Its foil drifts for SEAL.ms as it enters view, then stands.
const SEAL = { ms: 3600 };
const seal = document.querySelector('[data-seal]');
if (seal) {
  const near = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting) return;
    near.disconnect();
    const c = await shade(seal, [{ type: 'Holographic', id: 'foil', props: {
      shape: JSON.stringify({ type: 'circleSDF', radius: 0.48 }), edgeSoftness: 0.01, saturation: 0.55, foilScale: 1.2,
      roughness: 0.2, crinkle: 0.35, sparkle: 0.3, speed: 0.9, hueShift: 200,
    } }], 'seal__gl');
    if (!c) return;
    c.run(false);
    if (motion.matches) return;
    const seen = new IntersectionObserver(([f]) => {
      if (f.intersectionRatio < 0.6) return;
      seen.disconnect();
      c.run(true);
      setTimeout(() => c.run(false), SEAL.ms); // under 5 s: it moves, then stands
    }, { threshold: 0.6 });
    seen.observe(seal);
  }, { rootMargin: '400px 0px' });
  near.observe(seal);
}

// The hero. One isometric graph grows out of the finding on a still cobalt ground.
// The pointer sends light along fixed branches. A trace of scatter softens the graph without
// blurring the rings. The top of the finding is holographic foil, laid in the
// drawing (a foreignObject in the finding's group, so it moves and scales with it, clipped to the face by an SVG
// clipPath); each trace flashes it fluorescent as before, then the foil comes back with its spectrum turned a step.
// The field starts with the page. Only the foil waits for the first trace. Pause, a hidden tab or leaving the
// screen stops both. Reduced motion: still frames.
const FIELD = [
  { type: 'MeshGradient', id: 'mesh', props: { stops: [
    { color: '#13296e', position: 0 }, { color: '#2546a6', position: 0.35 }, { color: '#1f4fb4', position: 0.7 }, { color: '#172f86', position: 1 },
  ], colorSpace: 'oklab', count: 4, smoothness: 3, swirl: 0.1, drift: 0, speed: 0, seed: 7 } }, // still: the graph is the motion
  { type: 'DiffuseBlur', id: 'frost', props: { intensity: 0.22, edges: 'transparent', blendMode: 'screen', opacity: 0.76 }, children: [
    { type: 'IsoGraph', id: 'graph', props: {} },
  ] },
  { type: 'FilmGrain', id: 'grain', props: { strength: 0.12, bias: 2 } },
  { type: 'Vignette', id: 'shade', props: { color: '#0b1a52', center: { x: 0.6, y: 0.15 }, radius: 0.45, falloff: 0.9, intensity: 0.75 } },
];
const FOIL = { turnMs: 1100, by: 50, hue: 180 };
const scene = document.querySelector('[data-scene]');
const face = scene?.querySelector('.finding .f-t');
const hero = document.querySelector('.hero');
if (scene && face && hero && !matchMedia('(forced-colors: active)').matches) {
  let field = null;
  let foil = null;
  let running = false;
  let hue = FOIL.hue;
  let turning = 0;
  // Four fixed origins can overlap. Each pulse fades before its slot is reused.
  const sparks = [];
  const hopMs = 320;
  const trailMs = 10 * hopMs;
  let cursor, pending = false, spotFrame = 0;
  let wave = 1, lastTick = 0;
  const stopSpot = () => {
    cancelAnimationFrame(spotFrame);
    spotFrame = 0;
    lastTick = 0;
    wave = 1;
    pending = false;
    sparks.length = 0;
    field?.set('graph', { spot: 0, speed: 1, waveOpacity: 1 });
  };
  const tickSpot = (now) => {
    spotFrame = 0;
    if (!running || motion.matches) { stopSpot(); return; }
    const last = sparks[0];
    if (pending && (!last || now - last.born >= trailMs / 4)) {
      sparks.unshift({ x: cursor.x, y: cursor.y, born: now });
      if (sparks.length > 4) sparks.pop();
      pending = false;
    }
    if (!sparks.length) { stopSpot(); return; }
    // Freeze the wave's clock as well as fading it, so the grid cannot reroll under the pointer.
    const active = now - sparks[0].born < trailMs;
    const dt = lastTick ? now - lastTick : 0;
    lastTick = now;
    wave = clamp01(wave + (active ? -dt / 140 : dt / 460));
    if (!active && wave === 1) { stopSpot(); return; }
    const props = {
      spotCenter: cursor, spot: 1 - clamp01((now - cursor.at) / trailMs),
      speed: active ? 0 : 1, waveOpacity: easeInOut(wave),
    };
    for (let i = 0; i < 4; i++) {
      const s = sparks[i];
      props['spark' + i] = s ? { x: s.x, y: s.y, z: (now - s.born) / hopMs } : spark.default;
    }
    field?.set('graph', props);
    spotFrame = requestAnimationFrame(tickSpot);
  };
  hero.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch' || !field || !running || motion.matches) return;
    const h = hero.getBoundingClientRect();
    if (!h.width || !h.height) return;
    cursor = { x: clamp01((e.clientX - h.left) / h.width), y: clamp01((e.clientY - h.top) / h.height), at: performance.now() };
    pending = true;
    if (!spotFrame) spotFrame = requestAnimationFrame(tickSpot);
  });
  hero.addEventListener('pointerleave', () => { pending = false; });
  const runAll = () => { field?.run(running); foil?.run(running); if (!running) stopSpot(); };
  scene.addEventListener('running', (e) => { running = e.detail; runAll(); });
  // The graph starts at the finding. Only the brightness follows the copy's bounds.
  const place = () => {
    const h = hero.getBoundingClientRect();
    // Use the final SVG position even while the layers are rising into place.
    const f = scene.querySelector('[data-finding]').getBBox();
    const anchor = new DOMPoint(f.x + f.width / 2, f.y + f.height / 2).matrixTransform(scene.getScreenCTM());
    const label = hero.querySelector('.hero__kicker').getBoundingClientRect();
    const heading = hero.querySelector('h1 .line__in').getBoundingClientRect();
    const row = hero.querySelector('.hero__row').getBoundingClientRect();
    const caption = hero.querySelector('.stagecap').getBoundingClientRect();
    const center = { x: (anchor.x - h.left) / h.width, y: (anchor.y - h.top) / h.height };
    const kicker = { x: (label.right - h.left) / h.width, y: (label.bottom - h.top) / h.height };
    const title = { x: (heading.right - h.left) / h.width, y: ((caption.height ? caption.top : heading.top) - h.top) / h.height };
    field?.set('graph', { center, kicker, title, rowTop: (row.top - h.top) / h.height });
  };
  const SVG = 'http://www.w3.org/2000/svg';
  const mountField = async () => {
    const host = hero.querySelector('.hero__holo');
    field = await shade(host, FIELD, 'hero__gl', () => { field = null; });
    if (!field) return;
    place();
    new ResizeObserver(place).observe(hero);
    field.run(running);
  };
  const mountFace = async () => {
    const box = face.getBBox();
    const pts = Array.from({ length: face.points.length }, (_, i) => face.points.getItem(i)).map((p) => `${p.x},${p.y}`).join(' ');
    const clip = document.createElementNS(SVG, 'clipPath');
    clip.id = 'finding-face';
    const poly = document.createElementNS(SVG, 'polygon');
    poly.setAttribute('points', pts);
    clip.append(poly);
    const fo = document.createElementNS(SVG, 'foreignObject');
    fo.setAttribute('x', box.x); fo.setAttribute('y', box.y); fo.setAttribute('width', box.width); fo.setAttribute('height', box.height);
    fo.setAttribute('class', 'holo-slot');
    fo.setAttribute('clip-path', 'url(#finding-face)'); // an attribute: the reset of the drawing clears style, not this
    const host = document.createElement('div');
    host.className = 'holo';
    fo.append(host);
    const wrap = face.closest('[data-finding]');
    wrap.insertBefore(clip, wrap.firstChild);
    wrap.insertBefore(fo, face.closest('.slab')); // under the face's outline and its lines of text
    const unmount = () => { wrap.classList.remove('has-holo'); fo.remove(); clip.remove(); foil = null; };
    // a rectangle wider than the canvas: one even sheet of foil, no edge of its own
    foil = await shade(host, [{ type: 'Holographic', id: 'foil', props: {
      shape: JSON.stringify({ type: 'roundedRectSDF', radius: 1.6, height: 1.6 }), edgeSoftness: 0.01, saturation: 0.6,
      foilScale: 2, roughness: 0.2, crinkle: 0.4, sparkle: 0.45, speed: 1.2, hueShift: hue,
    } }], 'holo__gl', unmount);
    if (!foil) { unmount(); return; }
    wrap.classList.add('has-holo');
    foil.run(running);
  };
  // each trace turns the spectrum a step, eased, on top of the foil's own drift
  const turn = () => {
    if (!foil || motion.matches) return;
    cancelAnimationFrame(turning);
    const from = hue;
    hue = (hue + FOIL.by) % 360;
    const t0 = performance.now();
    const step = (now) => {
      const k = easeOut(clamp01((now - t0) / FOIL.turnMs));
      foil?.set('foil', { hueShift: (from + FOIL.by * k) % 360 });
      if (k < 1) turning = requestAnimationFrame(step);
    };
    turning = requestAnimationFrame(step);
  };
  mountField();
  if (motion.matches) addEventListener('load', mountFace, { once: true });
  else scene.addEventListener('trace', () => {
    mountFace();
    scene.addEventListener('trace', turn);
  }, { once: true });
}

window.__site = true; // last: tells the fallback in index.html that the script ran through
