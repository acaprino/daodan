'use strict';
// A synthetic probe only. No HTTP model server, provider key, shared display or project.
const { createInterface } = require('node:readline');
const { spawn } = require('node:child_process');
const path = require('node:path');
const assert = require('node:assert/strict');

const [, , mode, , test, goal] = process.argv;
const write = value => process.stdout.write(JSON.stringify(value) + '\n');
const stats = { requests: 0, direct: 0, before: [], after: [], agent: 'failed' };
// Monitor the worker independently of the model shim. Playwright uses pipes, X11 a local socket.
const { Socket } = require('node:net');
const connect = Socket.prototype.connect;
Socket.prototype.connect = function (...args) {
  const target = Array.isArray(args[0]) ? args[0][0] : args[0];
  if (!target?.path && typeof target !== 'string') {
    stats.direct++;
    throw new Error('Node network unavailable');
  }
  return connect.apply(this, args);
};
console.log = console.info = console.warn = () => {};

function options(input, authorize, adapter) {
  const lines = input[Symbol.asyncIterator]();
  const controller = new AbortController();
  const deny = () => { controller.abort(); throw new Error('refused'); };
  async function create(body) {
    if (!['live', 'readers'].includes(test) || body.stream || controller.signal.aborted || ++stats.requests > 8) deny();
    // Keep Midscene's own prompt and action history. Only the current screenshot crosses as an MCP image.
    let image;
    const messages = body.messages.map(({ role, content }) => {
      if (typeof content === 'string') return { role, content };
      const text = [];
      for (const part of content) {
        if (part.type === 'text') text.push(part.text);
        else if (part.type === 'image_url') image = part.image_url.url;
        else deny();
      }
      return { role, content: text.join('\n') };
    });
    if (!image) deny();
    write(adapter ? await adapter.capture(messages, stats.requests) : { messages, image });
    const answer = JSON.parse((await lines.next()).value);
    if (!answer) deny();
    return { choices: [{ message: { role: 'assistant', content: answer }, finish_reason: 'stop' }] };
  }
  return {
    deny,
    signal: controller.signal,
    settings: {
      cache: false, generateReport: false, autoPrintReportMsg: false, replanningCycleLimit: 8,
      // 1.20.1 needs a coordinate convention for act(). This selects its pixel bounding-box parser.
      // The only actual model is chosen by the Python host through Mukade.
      modelConfig: { MIDSCENE_MODEL_FAMILY: 'gpt-5', MIDSCENE_MODEL_NAME: 'mukade',
        MIDSCENE_MODEL_API_KEY: 'unused', MIDSCENE_MODEL_BASE_URL: 'http://127.0.0.1:1/v1',
        MIDSCENE_MODEL_RETRY_COUNT: '0' },
      createOpenAIClient: async () => ({ chat: { completions: { create } } }),
      async beforeInvokeAction(name, param) {
        const point = param?.locate?.center;
        const valid = name === 'Tap' && Array.isArray(point) && point.length === 2 && point.every(Number.isFinite);
        const ok = !controller.signal.aborted && stats.before.length < 8 &&
          (adapter ? (valid || name === 'PressRef') && await adapter.authorize(name, param)
            : valid && await authorize(point));
        stats.before.push(ok ? 'allowed' : 'denied');
        if (!ok) deny();
      },
      async afterInvokeAction(name) { stats.after.push(name === 'Tap' ? 'tap' : 'press'); },
    },
  };
}

async function web({ page, session, input }) {
  const { PlaywrightPageAgent, PlaywrightWebPage } = require('@midscene/web/playwright');
  const { Agent } = require('@midscene/core/agent');
  const doc = await page.evaluateHandle(() => document);
  const same = () => doc.evaluate(old => old === document);
  const adapter = test === 'readers' && require('./readers.cjs').browser(page, session, stats, mode === 'web-mixed');
  let view = adapter ? null : await session.observe(), choice;
  stats.dispatch = [];
  const { settings, signal, deny } = options(input, async point => {
    if (!view || !await same()) return false;
    const name = await page.evaluate(([x, y]) => document.elementFromPoint(x, y)?.textContent, point);
    if (!view.buttons.includes(name) || test === 'deny') return false;
    choice = { snapshot_id: view.snapshot_id, ref: 'r' + view.buttons.indexOf(name) };
    if (test.endsWith('swap')) {
      // A render between authorization and dispatch, with a different button under the approved point.
      await page.getByRole('button', { name, exact: true }).evaluate(button => {
        const replacement = button.cloneNode();
        replacement.textContent = 'Other';
        button.replaceWith(replacement);
      });
    }
    return true;
  }, adapter);
  // Alternative to a pre-click hook alone. Keep the planner but expose only Daodan's checked click.
  class CheckedPage extends PlaywrightWebPage {
    actionSpace() {
      if (adapter) return adapter.actions(super.actionSpace(), deny);
      const tap = super.actionSpace().find(a => a.name === 'Tap');
      assert(tap);
      return [{ ...tap, call: async () => {
        const command = choice;
        choice = null;
        const reply = await session.act(command);
        stats.dispatch.push(reply.status);
        assert(reply.status === 'executed' && reply.hit === view.buttons[Number(command.ref.slice(1))]);
        view = reply.view;
      } }];
    }
  }
  const agent = test.startsWith('checked') || test === 'live' || adapter
    ? new Agent(new CheckedPage(page, settings), settings)
    : new PlaywrightPageAgent(page, { ...settings, forceSameTabNavigation: false, forceChromeSelectRendering: false });
  try {
    if (test === 'live' || adapter) await agent.act(goal, { abortSignal: signal });
    else await agent.tap('Dark', { xpath: "//button[.='Dark']" });
    stats.agent = 'done';
  } catch { stats.agent = signal.aborted ? 'refused' : 'failed'; }
  finally { await agent.destroy(); }
  stats.sameDocument = await same();
  await doc.dispose();
  return stats;
}

async function desktop() {
  // The host supplies a private xvfb-run cookie directory. Never attach to a user's desktop.
  assert(process.env.XAUTHORITY?.startsWith(path.join(process.env.HOME, 'xvfb-run.')));
  const mixed = mode === 'tk-mixed';
  const window = spawn(process.argv[6], ['-I', '-B', path.join(__dirname, 'midscene_probe.py'),
    mixed ? '--tk-mixed' : '--tk-window'],
    { stdio: ['pipe', 'pipe', 'ignore'] });
  const lines = createInterface({ input: window.stdout })[Symbol.asyncIterator]();
  const input = createInterface({ input: process.stdin });
  try {
    const rects = JSON.parse((await lines.next()).value);
    const { ComputerDevice, ComputerAgent } = require('@midscene/computer');
    const inside = ([x, y]) => rects.some(
      ([left, top, w, h]) => x >= left && y >= top && x < left + w && y < top + h);
    async function observe() {
      window.stdin.write('observe\n');
      return JSON.parse((await lines.next()).value);
    }
    class MixedDevice extends ComputerDevice {
      actionSpace() { return adapter.actions(super.actionSpace(), deny); }
    }
    const device = test === 'readers' ? new MixedDevice() : new ComputerDevice();
    const adapter = test === 'readers' &&
      require('./readers.cjs').desktop(device, observe, inside, JSON.parse(process.argv[3]), mixed);
    const { settings, signal, deny } = options(input, inside, adapter);
    device.beforeInvokeAction = settings.beforeInvokeAction;
    device.afterInvokeAction = settings.afterInvokeAction;
    await device.connect();
    const agent = new ComputerAgent(device, settings);
    try {
      await agent.act(goal, { abortSignal: signal });
      stats.agent = 'done';
    } catch { stats.agent = signal.aborted ? 'refused' : 'failed'; }
    finally { await agent.destroy(); }
    window.stdin.end('read\n');
    write({ ...stats, ...JSON.parse((await lines.next()).value) });
  } finally { input.close(); window.kill(); }
}

(mode.startsWith('tk') ? desktop() : require('./session.cjs').run(web))
  .catch(() => { write({ ...stats, agent: 'driver_error' }); process.exitCode = 1; });
