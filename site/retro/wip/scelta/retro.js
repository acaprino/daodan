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

const systemMotion = matchMedia('(prefers-reduced-motion: reduce)');
let anyway = false;
try { anyway = sessionStorage.getItem('anima') === '1'; } catch {}
const motion = anyway ? { matches: false, addEventListener() {} } : systemMotion; // preview only: «Anima comunque»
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
// A graph that draws itself on the drawing's own isometric axes (edges at 30°, upright and at -30°), one step at a
// time: at each step the nodes one hop further out light up, round, with a small ring, and the edges to them draw
// from the nearer end. The newest part is fluorescent, what it has passed settles to a faint white; then the graph
// fades and a new one grows. Hops are counted on the lattice (hex distance from the source node).
const orthoGraph = (lib) => lib.defineShader({
  name: 'IsoGraph',
  animatedTime: { speed: 'speed' },
  props: {
    glow: { default: '#6ff6ff', transform: lib.transformColor },
    line: { default: '#ffffff', transform: lib.transformColor },
    center: { default: { x: 0.75, y: 0.35 }, transform: lib.transformPosition },
    density: { default: 12 },  // lattice rows down the height
    links: { default: 0.42 },  // share of lattice edges that are drawn
    stepTime: { default: 0.5 },// seconds a hop
    extent: { default: 12 },   // hops it grows
    rest: { default: 0.14 },   // opacity of what the front has passed
    nodeSize: { default: 3.2 },// node radius in pixels
    lag: { default: 0 },       // seconds this graph starts after the cycle does
    period: { default: 10 },   // seconds from one graph to the next
    seed: { default: 0 },
    speed: { default: 1 },
  },
  paint: lib.wgsl`
    let ps = viewport.y / density;
    let p = vec2f(uv.x * aspect, uv.y) * density;
    let sp = vec2f(center.x * aspect, center.y) * density;
    let si = round(sp.x / 0.8660254);
    let sj = round(sp.y - 0.5 * si);
    let cyc = floor(time / period);
    let tc = time - cyc * period - lag;
    let fade = 1.0 - smoothstep(period - 1.5, period, tc + lag);
    let k = vec3f(12.9898, 78.233, 37.719);
    let fi = p.x / 0.8660254;
    let fj = p.y - 0.5 * fi;
    let ci = floor(fi);
    let cj = floor(fj);
    let lw = 0.6 / ps;
    let nr = nodeSize / ps;
    let drawT = 0.7 * stepTime;
    let glowT = 2.0 * stepTime;
    let cs = cyc + seed * 17.0;
    var aMax = 0.0;
    var hMax = 0.0;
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
          let t0 = near * stepTime;
          let prog = smoothstep(0.0, 1.0, clamp((tc - t0) / drawT, 0.0, 1.0));
          let shown = step(sAlong, prog) * step(0.0, tc - t0) * (1.0 - smoothstep(extent - 2.0, extent, near));
          let age = tc - (t0 + sAlong * drawT);
          let head = 1.0 - smoothstep(0.0, glowT, age);
          let al = cov * shown * mix(rest, 1.0, head);
          if (al > aMax) { aMax = al; hMax = head; }
        }
        // incoming edges, for whether the node exists
        deg = deg + step(fract(sin(dot(vec3f((ni - 1.0) * 3.0, nj, cs), k)) * 43758.5453), links);
        deg = deg + step(fract(sin(dot(vec3f(ni * 3.0 + 1.0, nj - 1.0, cs), k)) * 43758.5453), links);
        deg = deg + step(fract(sin(dot(vec3f((ni - 1.0) * 3.0 + 2.0, nj + 1.0, cs), k)) * 43758.5453), links);
        let lit = dn * stepTime;
        let nAge = tc - lit;
        let nOn = step(0.5, deg) * step(0.0, nAge) * (1.0 - smoothstep(extent - 2.0, extent, dn));
        let r = length(p - np);
        let pop = smoothstep(0.0, 0.18, nAge);
        let disc = 1.0 - smoothstep(nr * pop - 1.0 / ps, nr * pop, r);
        let nHead = 1.0 - smoothstep(0.0, glowT * 1.5, nAge);
        let an = nOn * disc * mix(rest * 2.0, 1.0, nHead);
        if (an > aMax) { aMax = an; hMax = nHead; }
        let ringR = nr + clamp(nAge, 0.0, 0.6) * 14.0 / ps;
        let ring = nOn * (1.0 - smoothstep(0.0, 1.2 / ps, abs(r - ringR))) * (1.0 - smoothstep(0.0, 0.6, nAge)) * 0.8;
        if (ring > aMax) { aMax = ring; hMax = 1.0; }
      }
    }
    let c = mix(line.rgb, glow.rgb, hMax);
    return vec4f(c, aMax * fade);
  `,
});

let shaders = null;
const loadShaders = () => (shaders ??= (async () => {
  const say = (t) => { window.__diag = t; window.dispatchEvent(new Event('diag')); };
  if (!navigator.gpu) { say('Il browser qui non offre WebGPU: vedi le righe ferme, non lo shader.'); return null; }
  if (navigator.connection?.saveData) { say('Il browser è in modalità risparmio dati: lo shader non si scarica.'); return null; }
  if (!(await navigator.gpu.requestAdapter())) { say('WebGPU c’è ma non trova una scheda video utilizzabile: niente shader.'); return null; }
  say('Scarico la libreria degli shader…');
  const lib = await import('../../../vendor/shaders.js');
  const gpu = await lib.createSharedDevice();
  if (!gpu) { say('La scheda video non ha dato il dispositivo WebGPU: niente shader.'); return null; }
  return { createShader: lib.createShader, gpu, components: [orthoGraph(lib)] };
})().catch((e) => { window.__diag = 'Lo shader non si è caricato: ' + (e?.message || e); window.dispatchEvent(new Event('diag')); return null; }));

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

// The hero. Its field follows the drawing: a mesh of cobalt blues drifting slowly, the drawing's isometric lattice
// faint across it (it takes the place of the ruled lines), a fine grain, and a navy shade toward the foot, where the
// small text is. Each time a trace lands in a file, a wave leaves that tile and lights the lattice fluorescent as it
// crosses the field, then fades out before the next trace. The top of the finding is holographic foil, laid in the
// drawing (a foreignObject in the finding's group, so it moves and scales with it, clipped to the face by an SVG
// clipPath); each trace flashes it fluorescent as before, then the foil comes back with its spectrum turned a step.
// Both mount as the first trace starts, after the opening, and run while the drawing runs: its Pause button, a hidden
// tab and off screen stop them. Reduced motion: still frames, no wave.
const LATTICE = { cells: 12, rotation: 30, softness: 0 }; // rotated 30°: lines upright and at ±30°, as in the drawing
const MESH = { type: 'MeshGradient', id: 'mesh', props: { stops: [
  { color: '#13296e', position: 0 }, { color: '#2546a6', position: 0.35 }, { color: '#1f4fb4', position: 0.7 }, { color: '#172f86', position: 1 },
], colorSpace: 'oklab', count: 4, smoothness: 3, swirl: 0.1, drift: 0, speed: 0, seed: 7 } }; // still: the only motion is the variant's
const GRAIN = { type: 'FilmGrain', id: 'grain', props: { strength: 0.12, bias: 2 } };
const SHADE = { type: 'Vignette', id: 'shade', props: { color: '#0b1a52', center: { x: 0.6, y: 0.15 }, radius: 0.45, falloff: 0.9, intensity: 0.75 } };
const GRAPH = (id, props) => ({ type: 'IsoGraph', id, props: { blendMode: 'screen', ...props } });
const VARIANTS = {
  a: { name: 'Grafo isometrico', note: 'Il grafo nasce dal finding e cresce a scatti sugli assi del disegno, un nodo tondo per passo.', fromFinding: ['graph'], layers: [
    MESH, GRAPH('graph', { density: 12, links: 0.45, stepTime: 0.5, extent: 13, rest: 0.14, period: 10 }), GRAIN, SHADE] },
  b: { name: 'Due piani', note: 'Due grafi a profondità diverse: dietro uno più piccolo e tenue, davanti quello grande; danno il senso del 3D.', fromFinding: ['far', 'graph'], layers: [
    MESH,
    GRAPH('far', { density: 26, links: 0.42, stepTime: 0.32, extent: 22, rest: 0.07, nodeSize: 2, period: 10, seed: 3, opacity: 0.6 }),
    GRAPH('graph', { density: 11, links: 0.45, stepTime: 0.55, extent: 12, rest: 0.14, period: 10, lag: 0.6 }),
    GRAIN, SHADE] },
  c: { name: 'Grafo fitto', note: 'Una rete isometrica più fine che si accende a scatti veloci dal finding.', fromFinding: ['graph'], layers: [
    MESH, GRAPH('graph', { density: 20, links: 0.42, stepTime: 0.34, extent: 20, rest: 0.11, nodeSize: 2.6, period: 10 }), GRAIN, SHADE] },
};
let pick = location.hash.slice(1);
if (!VARIANTS[pick]) pick = 'a';
const VARIANT = VARIANTS[pick];
const FIELD = VARIANT.layers;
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
  const calm = () => { cancelAnimationFrame(waving); };
  const runAll = () => { field?.run(running); foil?.run(running); if (!running) calm(); };
  scene.addEventListener('running', (e) => { running = e.detail; runAll(); });
  // a wave from the tile the trace landed in, across the field, on the drawing's clock
  scene.addEventListener('land', (e) => {
    if (!field || !running || motion.matches || !VARIANT.wave) return;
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
    if (VARIANT.fromFinding) {
      const h = hero.getBoundingClientRect(), f = scene.querySelector('[data-finding]').getBoundingClientRect();
      for (const id of VARIANT.fromFinding) field.set(id, { center: { x: (f.left + f.width / 2 - h.left) / h.width, y: (f.top + f.height / 2 - h.top) / h.height } });
    }
    window.__diag = 'Shader attivo: ' + VARIANT.name + '.' + (systemMotion.matches && !anyway ? ' Il tuo sistema chiede animazioni ridotte, per questo è fermo.' : '');
    window.dispatchEvent(new Event('diag'));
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

// Preview only: a bar to choose the field, and why it moves or not.
{
  const bar = document.createElement('div');
  bar.className = 'pick';
  bar.innerHTML = `<style>
.pick{position:fixed;inset-inline:12px;bottom:12px;z-index:50;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:10px 12px;background:#0b1a52;color:#fff;border:1px solid #6ff6ff;font:500 14px/1.4 var(--mono,monospace)}
.pick__b{display:flex;gap:6px}.pick button{min-width:44px;min-height:44px;font:600 16px var(--mono,monospace);color:#fff;background:transparent;border:1px solid #ffffffc7;cursor:pointer}
.pick button[aria-pressed=true]{background:#6ff6ff;color:#0b1a52;border-color:#6ff6ff}.pick button:focus-visible{outline:2px solid #6ff6ff;outline-offset:2px}
.pick__t{flex:1 1 260px}.pick__t b{display:block}.pick__d{color:#ffffffc7;font-size:13px}.pick .pick__any{min-width:0;padding:0 12px;font-size:13px}
</style><div class="pick__b" role="group" aria-label="Sfondo"></div><div class="pick__t"><b></b><span class="pick__n"></span><div class="pick__d" aria-live="polite"></div></div>`;
  const row = bar.querySelector('.pick__b');
  for (const [k, v] of Object.entries(VARIANTS)) {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = k.toUpperCase(); b.title = v.name;
    b.setAttribute('aria-pressed', String(k === pick));
    b.addEventListener('click', () => { location.hash = k; location.reload(); });
    row.append(b);
  }
  bar.querySelector('b').textContent = pick.toUpperCase() + ' · ' + VARIANT.name;
  bar.querySelector('.pick__n').textContent = VARIANT.note;
  const d = bar.querySelector('.pick__d');
  const show = () => { d.textContent = window.__diag || 'Avvio lo shader alla prima traccia del disegno…'; };
  addEventListener('diag', show); show();
  if (systemMotion.matches && !anyway) {
    const any = document.createElement('button');
    any.type = 'button'; any.className = 'pick__any'; any.textContent = 'Anima comunque';
    any.addEventListener('click', () => { try { sessionStorage.setItem('anima', '1'); } catch {} location.reload(); });
    row.append(any);
  }
  document.body.append(bar);
}

window.__site = true; // last: tells the fallback in index.html that the script ran through
