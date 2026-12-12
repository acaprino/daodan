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
        scene.dispatchEvent(new CustomEvent('land', { detail: route.tile })); // the field's wave starts from the file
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
  new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; run(); }).observe(scene);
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
let shaders = null;
const loadShaders = () => (shaders ??= (async () => {
  if (!navigator.gpu || navigator.connection?.saveData) return null;
  if (!(await navigator.gpu.requestAdapter())) return null; // a GPU on the blocklist, a headless browser: no download
  const lib = await import('../vendor/shaders.js');
  const gpu = await lib.createSharedDevice();
  return gpu ? { createShader: lib.createShader, gpu } : null;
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
    shader = await lib.createShader(canvas, { components: layers }, { gpu: lib.gpu, disableTelemetry: true /* else 5% of visits report to shaders.com */, onReady: () => ready(), onError: failed });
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

// The hero. Its field follows the drawing: a mesh of cobalt blues drifting slowly, the drawing's isometric lattice
// faint across it (it takes the place of the ruled lines), a fine grain, and a navy shade toward the foot, where the
// small text is. Each time a trace lands in a file, a wave leaves that tile and lights the lattice fluorescent as it
// crosses the field, then fades out before the next trace. The top of the finding is holographic foil, laid in the
// drawing (a foreignObject in the finding's group, so it moves and scales with it, clipped to the face by an SVG
// clipPath); each trace flashes it fluorescent as before, then the foil comes back with its spectrum turned a step.
// Both mount as the first trace starts, after the opening, and run while the drawing runs: its Pause button, a hidden
// tab and off screen stop them. Reduced motion: still frames, no wave.
const LATTICE = { cells: 12, rotation: 30, softness: 0 }; // rotated 30°: lines upright and at ±30°, as in the drawing
const FIELD = [
  { type: 'MeshGradient', id: 'mesh', props: { stops: [
    { color: '#13296e', position: 0 }, { color: '#2546a6', position: 0.3 }, { color: '#1d3f9c', position: 0.55 },
    { color: '#1f56bf', position: 0.78 }, { color: '#172f86', position: 1 },
  ], colorSpace: 'oklab', count: 5, smoothness: 2.5, swirl: 0.25, drift: 0.5, speed: 0.5, seed: 7 } },
  { type: 'TriangularGrid', id: 'lattice', props: { ...LATTICE, colorA: '#000000', colorB: '#ffffff', thickness: 0.4, blendMode: 'screen', opacity: 0.05 } },
  { type: 'RoundedRect', id: 'zone', props: { center: { x: 0.5, y: 0.5 }, width: 0.01, height: 0.01, rounding: 0, softness: 0.1, visible: false } },
  { type: 'Ring', id: 'wave', props: { center: { x: 0.5, y: 0.5 }, radius: 0, thickness: 0.12, softness: 0.1, visible: false } },
  // the light stays inside the drawing's box (zone), never behind the text
  { type: 'Group', id: 'light', props: { maskSource: 'zone', blendMode: 'screen', opacity: 0 }, children: [
    { type: 'TriangularGrid', id: 'lit', props: { ...LATTICE, colorA: 'transparent', colorB: '#6ff6ff', thickness: 1, maskSource: 'wave' } },
    { type: 'Ring', id: 'front', props: { center: { x: 0.5, y: 0.5 }, radius: 0, thickness: 0.01, softness: 0.1, color: '#6ff6ff', opacity: 0.45 } },
  ] },
  { type: 'FilmGrain', id: 'grain', props: { strength: 0.18, bias: 2 } },
  { type: 'Vignette', id: 'shade', props: { color: '#0b1a52', center: { x: 0.6, y: 0.15 }, radius: 0.45, falloff: 0.9, intensity: 0.75 } },
];
// the wave: it grows over the drawing (to `reach` of its diagonal) in `ms`, eased out, and fades to nothing at its
// edge, so it never lights the lattice behind the text; it is over before the trace goes out
const WAVE = { ms: 1600, reach: 0.55, lit: 0.45 };
const FOIL = { turnMs: 1100, by: 50, hue: 180 };
const scene = document.querySelector('[data-scene]');
const face = scene?.querySelector('.finding .f-t');
const hero = document.querySelector('.hero');
if (scene && face && hero && !matchMedia('(forced-colors: active)').matches) {
  let field = null;
  let foil = null;
  let mounted = false;
  let running = true; // the foils mount at the first trace, so the drawing runs then
  let hue = FOIL.hue;
  let turning = 0;
  let waving = 0;
  const calm = () => { cancelAnimationFrame(waving); field?.set('light', { opacity: 0 }); };
  const runAll = () => { field?.run(running); foil?.run(running); if (!running) calm(); };
  scene.addEventListener('running', (e) => { running = e.detail; runAll(); });
  // a wave from the tile the trace landed in, across the field, on the drawing's clock
  scene.addEventListener('land', (e) => {
    if (!field || !running || motion.matches) return;
    const h = hero.getBoundingClientRect();
    const t = e.detail.getBoundingClientRect();
    const d = scene.getBoundingClientRect();
    const center = { x: (t.left + t.width / 2 - h.left) / h.width, y: (t.top + t.height / 2 - h.top) / h.height };
    const reach = (WAVE.reach * Math.hypot(d.width, d.height)) / h.height; // a ring's radius counts in the field's height
    field.set('zone', { center: { x: (d.left + d.width / 2 - h.left) / h.width, y: (d.top + d.height / 2 - h.top) / h.height }, width: d.width / 2 / h.height, height: d.height / 2 / h.height });
    cancelAnimationFrame(waving);
    const t0 = performance.now();
    const step = (now) => {
      const k = clamp01((now - t0) / WAVE.ms);
      const radius = reach * (1 - (1 - k) ** 2); // eased out (quad)
      const fade = 1 - k;
      field?.set('wave', { center, radius });
      field?.set('front', { center, radius });
      field?.set('light', { opacity: WAVE.lit * fade });
      if (k < 1) waving = requestAnimationFrame(step);
    };
    waving = requestAnimationFrame(step);
  });
  const SVG = 'http://www.w3.org/2000/svg';
  const mountField = async () => {
    const host = document.createElement('div');
    host.className = 'hero__holo';
    host.setAttribute('aria-hidden', 'true');
    hero.prepend(host);
    const ruled = () => { document.documentElement.classList.remove('holo-field'); field = null; host.remove(); };
    field = await shade(host, FIELD, 'hero__gl', ruled);
    if (!field) { host.remove(); return; }
    document.documentElement.classList.add('holo-field'); // the ruled lines give way to the living field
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
  const mount = () => {
    if (mounted) return;
    mounted = true;
    mountField();
    mountFace();
  };
  if (motion.matches) addEventListener('load', mount, { once: true });
  scene.addEventListener('trace', () => { if (!mounted) mount(); else turn(); });
}

window.__site = true; // last: tells the fallback in index.html that the script ran through
