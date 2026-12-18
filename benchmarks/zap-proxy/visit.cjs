'use strict';
// The product's explore() takes a pilot. Keep recordHar and failure injection in this fixture.
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const { explore } = require('./explore.cjs');

function partial(folder) {
  // Playwright writes a temporary artifact before publishing the context's final path.
  for (const name of fs.readdirSync(folder, { recursive: true })) {
    const file = folder + '/' + name;
    const info = fs.lstatSync(file, { throwIfNoEntry: false });
    if (!info?.isFile() || info.size !== 1024) continue;
    const prefix = fs.readFileSync(file, 'utf8');
    if (!prefix.includes('"log"') || !prefix.includes('"creator"') || !prefix.includes('"entries"')) continue;
    try { JSON.parse(prefix); } catch (error) {
      if (error instanceof SyntaxError) process.exit(91);
    }
  }
}

async function run() {
  const origin = 'http://localhost:3000';
  const folder = '/tmp/z1-recordings';
  process.umask(0o077);
  fs.mkdirSync(folder);
  const interrupt = process.argv[2] === 'write';
  if (interrupt) process.env.TMPDIR = folder;
  fs.mkdirSync('/daodan/out', { recursive: true });
  const browser = await chromium.launch({ args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  let visits = 0, closed = 0, active = 0, peak = 0;
  const pilot = {
    first: null,
    left: () => [],
    close: () => browser.close(),
    async visit() {
      if (visits > 0 && !fs.statSync(folder + '/1.har').size) throw new Error('initial HAR missing');
      const path = folder + '/' + (++visits) + '.har';
      const context = await browser.newContext({
        recordHar: { path, mode: 'full', content: 'embed', urlFilter: origin + '/**' }
      });
      const page = await context.newPage();
      peak = Math.max(peak, ++active);
      return { context, page, close: async () => {
        if (interrupt) {
          process.on('SIGXFSZ', () => partial(folder));
          execFileSync('prlimit', ['--pid', String(process.pid), '--fsize=1024:1024']);
          try { await context.close(); } finally { partial(folder); }
          process.exit(92);
        }
        await context.close();
        if (fs.statSync(path).size > 0) ++closed;
        --active;
      }};
    }
  };
  await explore({ address: origin + '/' }, '/daodan/out', '0', [], pilot, null);
  const report = { visits, closed, peak, browserClosed: !browser.isConnected(), chrome: browser.version() };
  fs.writeFileSync('/daodan/out/visits.json', JSON.stringify(report));
}

run().then(() => process.exit(0), () => process.exit(2));
