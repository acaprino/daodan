// index.html holds every word of the page and its drawings in their final state; this file only animates them.
// One requestAnimationFrame loop runs the hero drawing, and only while it is on screen.

window.__site = true; // tells the fallback in index.html that the script did start

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const easeOutCubic = (t) => 1 - (1 - t) ** 3;

/* ------------------------------------------------------------ the hero drawing: a finding traced to its file */

// Each route runs from the finding, along the map, down to one file. One at a time: the line draws, the file
// lights and the readout names it, then the next route starts.
const DRAW = 1300;
const HOLD = 2400;
const FADE = 450;

const scene = document.querySelector('[data-scene]');
if (scene && !reduced) {
  const routes = [...scene.querySelectorAll('[data-route]')];
  const cite = document.querySelector('[data-cite]');
  const count = document.querySelector('[data-route-n]');
  const lit = (route, on) => {
    scene.querySelector(`.tile[data-tile="${route.dataset.tile}"]`).classList.toggle('is-on', on);
    scene.querySelector(`.node[data-node="${route.dataset.node}"]`).classList.toggle('is-on', on);
  };
  let index = 0;
  let phase = 'hold'; // the page arrives with the first route drawn
  let since = 0;
  let visible = false;
  let frame = 0;
  const tick = (now) => {
    frame = 0;
    if (!visible) return;
    if (!since) since = now;
    const route = routes[index];
    const t = now - since;
    if (phase === 'draw') {
      route.style.opacity = '1';
      route.style.strokeDashoffset = String(1 - easeOutCubic(Math.min(1, t / DRAW)));
      if (t >= DRAW) {
        lit(route, true);
        cite.textContent = route.dataset.cite;
        count.textContent = String(index + 1).padStart(2, '0');
        phase = 'hold';
        since = now;
      }
    } else if (phase === 'hold' && t >= HOLD) {
      phase = 'fade';
      since = now;
    } else if (phase === 'fade') {
      route.style.strokeDashoffset = '0';
      route.style.opacity = String(1 - Math.min(1, t / FADE));
      if (t >= FADE) {
        lit(route, false);
        route.classList.remove('is-on');
        index = (index + 1) % routes.length;
        phase = 'draw';
        since = now;
      }
    }
    frame = requestAnimationFrame(tick);
  };
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    since = 0; // a route that was mid-way starts its phase again
    if (visible && !frame) frame = requestAnimationFrame(tick);
  }).observe(scene);
}

/* ------------------------------------------------------------ set up: one step open, its command in the terminal */

for (const root of document.querySelectorAll('[data-setup]')) {
  const steps = [...root.querySelectorAll('[data-step]')];
  const lines = [...root.querySelectorAll('[data-line]')];
  const show = (index) => {
    steps.forEach((step, i) => {
      step.classList.toggle('is-on', i === index);
      step.querySelector('.step__btn').setAttribute('aria-expanded', String(i === index));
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
