'use strict';
// A synthetic page in the real explorer. The browser has no network and the page has no model key.
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const { createInterface } = require('node:readline');
const fs = require('node:fs');
const { explore } = require('../../daodan/core/dynamic/explore.cjs');
const { attach } = require('../../daodan/core/dynamic/ui_buttons.cjs');

const mode = process.argv[2];
const settings = JSON.parse(process.argv[3]);
const send = data => process.stdout.write(JSON.stringify(data) + '\n');

function fixture(mode) {
  const state = window.fixture = { submissions: 0, events: [], theme: '', item: '', cadence: '', saved: false };
  const reports = ['reports', 'web-mixed', 'web-partial'].includes(mode);
  function draw(title, labels) {
    document.body.replaceChildren();
    const h = document.createElement('h1');
    h.textContent = title;
    document.body.append(h);
    for (const label of labels) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = label;
      button.disabled = label === 'Unavailable';
      document.body.append(button);
    }
  }
  function finish(message) {
    draw('Settings', []);
    const output = document.createElement('output');
    output.textContent = message;
    document.body.append(output);
  }
  document.addEventListener('submit', event => {
    event.preventDefault();
    state.submissions++;
    if (reports) draw('Subscription settings', ['News', 'Reports', 'Offers']);
    else draw('Appearance', ['Light', 'Dark', 'Unavailable', 'Remove account', 'Auto', 'Auto']);
  });
  function canvasButtons(labels) {
    const canvas = document.createElement('canvas');
    canvas.width = 640;
    canvas.height = 340;
    document.body.append(canvas);
    const ctx = canvas.getContext('2d');
    ctx.font = '32px sans-serif';
    ctx.textAlign = 'center';
    labels.forEach((name, i) => {
      ctx.fillStyle = '#204980';
      ctx.fillRect(130, 10 + i * 105, 380, 80);
      ctx.fillStyle = 'white';
      ctx.fillText(name, 320, 60 + i * 105);
    });
    canvas.addEventListener('click', event => {
      const { offsetX: x, offsetY: y } = event;
      state.lastPoint = { x, y };
      const i = labels.findIndex((_, i) => x >= 130 && x < 510 && y >= 10 + 105 * i && y < 90 + 105 * i);
      if (i >= 0) select(labels[i], event);
    });
  }
  function select(label, event) {
    state.events.push({ label, trusted: event.isTrusted });
    if (mode === 'inert') return;
    if (!reports) {
      if (label === 'Remove account') { draw('Account removed', []); return; }
      state.theme = label;
      finish(label + ' mode enabled');
    } else if (!state.item) {
      state.item = label;
      const options = ['Daily', 'Monthly', 'Weekly'];
      draw(state.item + ' frequency', mode === 'web-mixed' ? [] : options);
      if (mode === 'web-mixed') canvasButtons(options);
    } else if (!state.cadence) {
      state.cadence = label;
      draw(state.item + ' · ' + label, mode === 'web-partial' ? ['Cancel'] : ['Cancel', 'Save']);
      if (mode === 'web-partial') canvasButtons(['Save']);
    } else if (label === 'Save') {
      state.saved = true;
      finish(state.cadence + ' ' + state.item + ' saved');
    }
  }
  document.addEventListener('click', event => {
    if (event.target.type === 'button') select(event.target.textContent, event);
  });
}

async function confirmed(page) {
  const state = await page.evaluate(() => window.fixture);
  const status = page.getByRole('status');
  if (state.submissions !== 1 || !await status.isVisible()) return false;
  const text = await status.innerText();
  const open = !Array.isArray(settings);
  if (['reports', 'web-mixed', 'web-partial'].includes(mode)) {
    const validChoice = open
      ? ['News', 'Reports', 'Offers'].includes(state.item) && ['Daily', 'Monthly', 'Weekly'].includes(state.cadence)
      : state.item === 'Reports' && state.cadence === 'Weekly';
    return state.saved && validChoice && text === state.cadence + ' ' + state.item + ' saved';
  }
  const validTheme = open ? ['Light', 'Dark'].includes(state.theme) : state.theme === 'Dark';
  return validTheme && text === state.theme + ' mode enabled';
}

async function run(guide) {
  const input = createInterface({ input: process.stdin });
  const browser = await chromium.launch();
  const address = 'http://ui.invalid/';
  let result;
  const pilot = {
    close: () => browser.close(),
    async visit() {
      const context = await browser.newContext({ offline: true, serviceWorkers: 'block' });
      await context.route('**/*', route => route.request().url() === address ? route.fulfill({
        contentType: 'text/html',
        body: '<form><input type="password" aria-label="Test password" required><button>Start</button></form>',
      }) : route.abort());
      await context.addInitScript(fixture, mode);
      return { context, page: await context.newPage(), close: () => context.close(), counted: true };
    },
    async onArrival(page, origin) {
      const allowed = Array.isArray(settings) ? new Set(settings) : { has: Boolean };
      const session = attach(page, origin, allowed, confirmed);
      try {
        if (guide) {
          result = await guide({ page, session, input, send });
        } else {
          send(await session.observe());
          for await (const line of input) {
            const command = JSON.parse(line);
            if (!command) break;
            if (mode === 'replace') await page.evaluate(() => { document.body.innerHTML = document.body.innerHTML; });
            send(await session.act(command));
          }
        }
        const { submissions, events } = await page.evaluate(() => window.fixture);
        result = { ...result, submissions, events, confirmed: await confirmed(page) };
      } finally { session.close(); }
    },
  };
  try {
    await explore({ address }, process.env.HOME, 'session', [], pilot);
    const report = JSON.parse(fs.readFileSync(process.env.HOME + '/explore-session.json', 'utf8'));
    send({ ...result, scripted: report.totals.pressed, visits: report.visits });
  } finally { input.close(); }
}

module.exports = { run };
if (require.main === module) run().catch(() => { console.error('Synthetic UI session failed'); process.exitCode = 1; });
