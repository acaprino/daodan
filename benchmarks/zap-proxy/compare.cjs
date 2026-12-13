'use strict';
// Fixed synthetic controls only. Chromium uses the product environment unless the router is selected.
const fs = require('node:fs');
const net = require('node:net');
const { chromium } = require('/work/package');
const app = 'http://localhost:3000';
const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
let stage = 'start';

function connected(port) {
  return new Promise((resolve, reject) => {
    const socket = net.connect(port, '127.0.0.1');
    socket.setTimeout(2000, () => socket.destroy(new Error('listener timeout')));
    socket.once('connect', () => { socket.destroy(); resolve(true); });
    socket.once('error', error => error.code === 'ECONNREFUSED' ? resolve(false) : reject(error));
  });
}

async function wait(port) {
  for (let i = 0; i < 180; ++i) {
    if (await connected(port)) return;
    await pause(500);
  }
  throw new Error('listener unavailable');
}

async function networkControl(mode, ports = [3000, 8090, 8091]) {
    stage = 'listeners';
    if (mode === 'proxy') await wait(8090);
    await wait(8091);
    stage = 'files';
    const paths = ['/tmp/key', '/tmp/zap.log', '/tmp/session', '/tmp/haproxy.cfg',
      '/to-app', '/to-zap', '/to-gate', '/var/run/docker.sock', '/run/kiri.sock'];
    const hidden = !('FIXTURE_KEY' in process.env) && fs.statSync(__filename).isFile()
      && paths.every(p => !fs.lstatSync(p, { throwIfNoEntry: false }));
    const control = { open: [], private: hidden, namespace: fs.readlinkSync('/proc/self/ns/net') };
    stage = 'controls';
    for (const port of ports) if (await connected(port)) control.open.push(port);
    if (mode === 'isolated') {
      stage = 'interfaces';
      // sysfs also exposes control files such as bonding_masters alongside device links.
      const up = fs.readdirSync('/sys/class/net').filter(name => {
        const path = '/sys/class/net/' + name;
        if (fs.statSync(path).isFile()) return false;
        const flags = Number(fs.readFileSync(path + '/flags', 'utf8').trim());
        if (!Number.isInteger(flags)) throw new Error('invalid network flags');
        return flags & 1;
      });
      control.loopback_only = up.length === 1 && up[0] === 'lo';
    }
    return control;
}

async function run(mode) {
  const options = { args: ['--no-sandbox', '--disable-dev-shm-usage'] };
  let control;
  if (mode === 'proxy' || mode === 'isolated') {
    control = await networkControl(mode);
    options.proxy = { server: 'http://127.0.0.1:8091', bypass: '<-loopback>' };
  }
  stage = 'launch';
  const browser = await chromium.launch(options);
  const har = '/recordings/app.har';
  const context = await browser.newContext(mode === 'offline' ? {
    recordHar: { path: har, mode: 'full', content: 'embed', urlFilter: app + '/**' }
  } : {});
  const replies = [];
  for (const url of [app + '/seed', 'http://other.test/x', app + '/decoy', 'https://other.test/x', app + '/error']) {
    // A refused CONNECT can leave a pending browser error page. Observe the actual HTTP
    // response and keep that navigation separate from the next fixture page.
    stage = 'page-' + replies.length;
    const page = await context.newPage();
    let status = null;
    page.on('response', r => { if (r.url() === url && r.request().isNavigationRequest()) status = r.status(); });
    try { await page.goto(url, { timeout: 15000 }); }
    catch (error) { if (!url.startsWith('https://other.test/') && status === null) throw error; }
    replies.push(status);
    await page.close();
  }
  stage = 'close';
  await context.close();
  await browser.close();
  if (mode === 'offline') fs.chmodSync(har, 0o444);
  console.log(JSON.stringify({ chrome: browser.version(), replies, closed: !browser.isConnected(), control }));
}

module.exports = { networkControl };
if (require.main === module) run(process.argv[2]).catch(error => {
  const codes = ['ERR_CONNECTION_RESET', 'ERR_EMPTY_RESPONSE', 'ERR_PROXY_CONNECTION_FAILED',
    'ERR_TUNNEL_CONNECTION_FAILED', 'ERR_NAME_NOT_RESOLVED', 'ERR_INTERNET_DISCONNECTED',
    'ERR_HTTP_RESPONSE_CODE_FAILURE', 'ECONNREFUSED', 'EACCES', 'ENOENT', 'Timeout'];
  const reason = codes.find(code => error.message.includes(code)) || 'other';
  console.log(JSON.stringify({ stage, reason }));
  process.exit(2);
});
