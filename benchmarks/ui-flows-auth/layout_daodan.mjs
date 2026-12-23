// The known defects of `layout.md`, case 2: three presses on Daodan's own committed pages, before and after PR 193.
//
//   for r in before:03c1d6200^1 after:03c1d6200; do
//     mkdir -p <folder>/${r%%:*}; git archive ${r#*:} daodan/assets viewer/test site | tar x -C <folder>/${r%%:*}; done
//   python -B benchmarks/ui-flows-auth/layout_driver.py <folder>/driver
//   DAODAN_PLAYWRIGHT=<playwright-core> CHROMIUM=<browser> node benchmarks/ui-flows-auth/layout_daodan.mjs <folder>
//
// The pages are the built ones of each commit; the answers of the server are the fixtures of Daodan's browser suite,
// those of the merge on both sides. Nothing is built and no project is analysed.
import { copyFileSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url), folder = path.resolve(process.argv[2]);
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const { controlsOf } = require(path.join(folder, 'driver/explore.cjs')), layout = require(path.join(folder, 'driver/layout.cjs'));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const read = async page => controlsOf(await page.ariaSnapshotJSON({ mode: 'ai' }));
const calm = async page => { // the controls once they stay the same for a second
  for (let last = '', same = 0; same < 4;) {
    const now = JSON.stringify((await read(page)).map(layout.keyOf));
    same = now === last ? same + 1 : 0; last = now;
    await page.waitForTimeout(250);
  }
};

// One press on the control `wanted`, with the measure around it as in the explorer.
async function pressed(page, wanted) {
  await calm(page);
  const moving = await layout.restless(page, await read(page)), controls = await read(page), target = controls.find(wanted);
  const done = await layout.hold(page, controls, target, { controlsOf, moving, check: true });
  await page.getByRef(target.ref).click();
  await page.waitForTimeout(400);
  const { read: seen, check, ...found } = await done();
  await done.refusals();
  return { found, check };
}

const SCREENS = {
  'branch field after the check': async ({ page, serve }) => {
    await serve({ context: null, job: { state: 'idle' } });
    await page.getByRole('textbox', { name: 'URL GitHub' }).fill('https://github.com/demo/shop');
    return pressed(page, c => c.name === 'Verifica accesso');
  },
  'last "Mostra altri risultati"': async ({ page }) => {
    await page.getByRole('list', { name: 'Percorso di analisi' }).getByRole('button', { name: /^Sicurezza dipendenze/ }).click();
    await page.getByRole('button', { name: 'Ricontrolla dipendenze', exact: true }).click(); // the list is the fresh check's
    await page.getByText('Ricontrollo sul catalogo locale').waitFor();
    const more = c => c.name === 'Mostra altri risultati';
    const rows = () => page.getByText(/MAL-test-/).count();
    for (;;) { // the press that finds nothing more to add is the last
      const before = await rows(), last = await pressed(page, more), after = await rows();
      const left = (await read(page)).find(more);
      if (!left || after === before || await page.getByRef(left.ref).getAttribute('aria-disabled') === 'true') return last;
    }
  },
};

async function app(browser, root, screen) {
  const { respond, stream, fresh } = await import(pathToFileURL(path.join(root, 'viewer/test/serve.mjs')));
  const context = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  await context.route('http://daodan.test/**', respond);
  const page = await context.newPage();
  await page.addInitScript(stream, fresh);
  await page.goto('http://daodan.test/app/?token=test');
  await page.getByRole('list', { name: 'Percorso di analisi' }).waitFor();
  try { return await screen({ page, serve: patch => page.evaluate(state => window.setServerState(state), patch) }); }
  finally { await context.close(); }
}

async function site(browser, root) {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
  await context.route('http://daodan.site/**', async route => {
    const name = new URL(route.request().url()).pathname.replace(/\/$/, '/index.html');
    await readFile(path.join(root, 'site', name)).then(body => route.fulfill({ body, contentType: TYPES[path.extname(name)] || 'application/octet-stream' }),
      () => route.fulfill({ status: 404 }));
  });
  const page = await context.newPage();
  await page.goto('http://daodan.site/');
  try { return await pressed(page, c => c.name === 'Copy install command' && c.occurrence === 0); }
  finally { await context.close(); }
}

copyFileSync(path.join(folder, 'after/viewer/test/serve.mjs'), path.join(folder, 'before/viewer/test/serve.mjs'));
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
try {
  const jobs = Object.entries(SCREENS).map(([name, screen]) => [name, root => app(browser, root, screen)])
    .concat([['copy button of the site', root => site(browser, root)]]);
  const rows = await Promise.all(jobs.flatMap(([name, run]) => ['before', 'after'].map(async side =>
    ({ name, side, ...await run(path.join(folder, side)).catch(error => ({ error: String(error.message).split('\n')[0] })) }))));
  for (const row of rows) console.log(JSON.stringify(row));
} finally { await browser.close(); }
