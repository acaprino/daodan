import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import {
  askRequests, stopAskRequests, sourceRequests, checkRequests, commandRequests, engineRequests, errors, fresh, graph, graphRequests, groups, hostRequests, markRequests, marksAsked, mode, opened, plan, planDone, quiet,
  releaseRequests, respond, REVIEW, run, selectRequests, stream, viewRequests, visualJsonRequests,
} from './serve.mjs';

const browser = await chromium.launch({ executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH });
try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 850 } });
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  page.on('pageerror', error => { errors.push(error.message); console.error(error); });
  // Deliver real packaged assets and the layout worker. Only the repository and run responses are fixtures.
  await context.route('http://daodan.test/**', respond);
  await page.addInitScript(stream, fresh);
  await page.goto('http://daodan.test/app/?token=test');
  // What a person meets, by role, name and words, on the two pages. The scheme is what `applyTheme` writes on the root.
  const selectable = locator => locator.evaluate(el => getComputedStyle(el).userSelect !== 'none');
  const palette = page.getByRole('dialog', { name: 'Digita un comando' });
  const choose = async command => {
    await page.keyboard.press('Control+k');
    await palette.getByRole('option', { name: command }).first().click();  // the same command can also be in Recents
  };
  const schemeIs = (where, wanted) => where.waitForFunction(value => document.documentElement.dataset.scheme === value, wanted);
  const kept = () => page.evaluate(() => localStorage.getItem('daodan.theme'));
  const fits = () => page.waitForFunction(() => document.documentElement.scrollWidth <= innerWidth).then(() => true, () => false);  // once the frame has the width
  const focused = locator => locator.evaluate(el => el === document.activeElement);
  const main = page.getByRole('main');
  const line = text => page.getByRole('status').filter({ hasText: text });  // the status row, and what it says
  const inMain = () => page.evaluate(() => !!document.activeElement?.closest('main'));
  const onContent = () => page.waitForFunction(() => document.activeElement?.tagName === 'MAIN');  // the focus is on the content itself
  // The steps of the analysis: the path (Repository, then the steps of the plan), the step on the screen, its title, its foot, and what
  // opens in place.
  const STEPS = ['Repository', 'Elenco dei file', 'Lettura del codice', 'Tecnologie', 'Moduli', 'Chiamate', 'Punti di ingresso', 'Esecuzione', 'Grafo finale', 'Sicurezza dipendenze'];
  const NUMBERED = Object.fromEntries(STEPS.map((name, at) => [name, at ? `${at}. ${name}` : name]));
  const failing = (id, cause = 'memoria') => ({ ...plan, steps: plan.steps.map(one => (one.id === id ? { ...one, state: 'failed', cause, remedy: undefined } : one)) });
  const path = main.getByRole('list', { name: 'Percorso di analisi', exact: true });
  const step = name => path.getByRole('listitem').filter({ hasText: new RegExp(name) });
  const stage = name => path.getByRole('button', { name: new RegExp(`^${name}`) });  // a step that can be opened
  const stageSays = (name, word) => step(name).filter({ hasText: `, ${word}` }).waitFor();
  const stepPanel = name => main.getByRole('region', { name: NUMBERED[name] ?? name, exact: true });
  const onTitle = name => page.waitForFunction(title => document.activeElement?.id === 'step' && document.activeElement.getAttribute('aria-label') === title, NUMBERED[name]);
  const footBar = page.locator('[data-slot="app-shell-actions"]');
  const forward = name => footBar.getByRole('button', { name, exact: true }), back = footBar.getByRole('button', { name: 'Indietro', exact: true });
  const fold = label => main.getByRole('button', { name: new RegExp(`^${label}`) }).click();
  const footAt = async () => {
    const [from, to] = [await back.boundingBox(), await footBar.getByRole('button').last().boundingBox()];
    return [from.x, from.y, to.x + to.width, to.y].map(Math.round);
  };
  const busyNow = button => button.and(page.locator('[aria-busy="true"]')).waitFor();

  {  // The App.
    const bar = page.getByRole('toolbar', { name: 'Daodan', exact: true });
    const views = page.getByRole('navigation', { name: 'Viste', exact: true });
    const tab = name => views.getByRole('button', { name: new RegExp(`^${name}`) });
    const screen = name => page.getByRole('main', { name, exact: true }).waitFor();
    const panel = stepPanel;
    const wrong = text => main.getByRole('alert').filter({ hasText: text });  // what a field, or the server, says is wrong
    const serve = patch => page.evaluate(state => window.setServerState(state), patch);
    await stage('Repository').waitFor();
    assert.equal(await page.title(), 'Daodan · Analisi');
    await page.getByRole('button', { name: 'Espandi la barra laterale' }).waitFor();  // the places start as icons
    // Light, dark and the system's theme are commands, and the choice is kept.
    await page.keyboard.press('Control+k');
    await palette.getByRole('option', { name: 'Tema scuro' }).waitFor();
    await page.keyboard.press('Escape');
    await palette.waitFor({ state: 'detached' });
    await choose('Tema scuro');
    await schemeIs(page, 'dark');
    assert.equal(await kept(), 'dark');
    await page.reload();
    await stage('Repository').waitFor();
    await schemeIs(page, 'dark');
    await page.getByRole('button', { name: 'Comandi', exact: true }).click();
    await palette.waitFor();
    await page.keyboard.press('Escape');
    await palette.waitFor({ state: 'detached' });
    // The frame: the places in the sidebar, the context in the row at the top, the service and the keys at the foot.
    for (const name of ['Panoramica', 'Analisi', 'Grafo', 'Codice', 'Modifiche', 'Problemi', 'Esplorazione', 'Motore', 'Macchine']) await tab(name).waitFor();
    assert.equal(await tab('Analisi').getAttribute('aria-current'), 'page');
    await page.evaluate(() => document.fonts.ready);
    const beside = (await tab('Motore').boundingBox()).y;  // before there is a graph to count
    await line('Contesto pronto').waitFor();
    const where = line('Analisi completata').getByText('demo/shop', { exact: true });  // its branch and commit are on a wider window, and on the repository's step
    await where.waitFor();
    assert.ok(await selectable(where));
    const foot = page.getByRole('contentinfo');
    assert.match(await foot.innerText(), /App locale · Motore: Claude Code/);
    const keys = () => foot.getByRole('list', { name: 'Tasti' }).innerText();  // Ctrl+K is on its button
    assert.match(await keys(), /F6\s*Regione successiva/);
    assert.doesNotMatch(await keys(), /Ctrl\s*[KF]/);  // this stage has no search
    // The path, the whole of it in sight: the step on the screen, how each is, and why one cannot be opened. The title takes no focus as it opens.
    assert.deepEqual(await step('Repository').evaluateAll(all => all.map(el => el.getAttribute('aria-current'))), ['step']);
    for (const name of STEPS) await stageSays(name, 'completato');
    assert.ok(!(await page.evaluate(() => document.activeElement?.id === 'step')));
    assert.ok(await back.isDisabled());  // off on the first step, and there
    const place = await footAt();
    await footBar.getByText('Poi: Elenco dei file', { exact: true }).waitFor();
    await forward('Continua').waitFor();
    await serve({ context: null, job: { state: 'idle' } });
    await line('Nessuna repository').waitFor();
    await main.getByRole('heading', { name: 'Analizza una repository GitHub' }).waitFor();
    assert.equal(await main.getByRole('region', { name: 'Progetto attivo' }).count(), 0);
    assert.ok(await forward('Verifica accesso').isDisabled());
    await footBar.getByText('Scrivi l’URL della repository.', { exact: true }).waitFor();
    assert.deepEqual(await footAt(), place);
    await serve({ run: { pass: { state: 'running' }, plan } });  // the steps are the plan's: done, under way, to do
    await stageSays('Chiamate', 'in corso');
    await stageSays('Punti di ingresso', 'da fare');  // pending: Sigrid's upcoming
    await line('Analisi in corso').filter({ hasText: '44%' }).waitFor();  // four of nine
    assert.equal(await line('Analisi in corso').getByText('44%', { exact: true }).getAttribute('aria-hidden'), 'true');  // the row is announced: not at every percent
    await page.getByRole('progressbar', { name: 'Passi completati della pipeline' }).waitFor();
    await serve({ run: { pass: { state: 'failed' }, plan: failing('link_calls') } });
    await stageSays('Chiamate', 'non riuscito');
    await serve({});
    await stageSays('Chiamate', 'completato');
    // The repository: its address is checked, then the branch can be chosen, and what follows it has not moved. One button goes on, and says why it waits.
    await serve({ context: null, job: { state: 'idle' } });
    const address = main.getByRole('textbox', { name: 'URL GitHub' });
    const verify = forward('Verifica accesso'), prepare = forward('Avvia l’analisi');
    const branch = main.getByRole('combobox', { name: 'Branch da analizzare' });
    await verify.and(page.locator(':disabled')).waitFor();
    assert.ok(await branch.isDisabled());
    assert.match(await branch.innerText(), /Prima verifica l’accesso/);
    const runs = main.getByRole('switch', { name: 'Esegui i test e le app del progetto' }), still = (await runs.boundingBox()).y;
    await address.fill('https://github.com/demo');
    await footBar.getByText('Poi: il branch', { exact: true }).waitFor();
    await verify.click();
    await wrong('senza percorsi aggiuntivi').waitFor();
    assert.ok(await focused(address));
    await address.fill('https://github.com/demo/s');
    await wrong('senza percorsi aggiuntivi').waitFor({ state: 'detached' });
    await address.fill('https://github.com/demo');
    await address.press('Enter');
    await wrong('senza percorsi aggiuntivi').waitFor();
    assert.equal(checkRequests.length, 0);
    await address.fill('https://github.com/demo/shop');
    mode.checkDelay = 1000;
    await address.press('Enter');
    await busyNow(forward('Verifica…'));
    await footBar.getByText('Verifica in corso.', { exact: true }).waitFor();
    assert.deepEqual(await footAt(), place);
    await address.press('Enter');  // a check in course is not asked again
    await page.getByText('demo/shop: 2 branch letti da GitHub.', { exact: true }).waitFor();
    assert.deepEqual(checkRequests, [{ url: 'https://github.com/demo/shop' }]);
    mode.checkDelay = 0;
    await prepare.waitFor();
    assert.match(await branch.innerText(), /main · 1{12} · predefinito/);
    assert.equal((await runs.boundingBox()).y, still);
    await branch.click();
    await page.getByRole('option', { name: /^dev/ }).click();
    assert.match(await branch.innerText(), /dev · 2{12}/);
    mode.selectRefused = 'lavoro in corso';
    await prepare.click();
    await wrong('Selezione non riuscita.').filter({ hasText: 'lavoro in corso' }).waitFor();
    mode.selectRefused = '';
    await prepare.click();
    await line('Preparazione in corso').waitFor();
    assert.deepEqual(selectRequests.at(-1), { url: 'https://github.com/demo/shop', branch: 'dev' });
    await busyNow(forward('Preparazione…'));
    await footBar.getByText('Preparazione in corso.', { exact: true }).waitFor();
    await main.getByText('Preparazione in corso: Checkout del branch · dev.', { exact: true }).waitFor();
    await main.getByRole('progressbar', { name: 'Preparazione in corso' }).waitFor();
    assert.equal(await path.count(), 0);  // there is no plan to navigate yet
    assert.equal(await wrong('Selezione non riuscita.').count(), 0);
    await serve({ context: null, job: { state: 'failed', step: 'checkout', detail: 'branch non trovato' } });
    await wrong('Preparazione non riuscita (Checkout del branch).').filter({ hasText: 'branch non trovato' }).waitFor();
    await line('Nessuna repository').filter({ hasText: 'Preparazione non riuscita' }).waitFor();
    await prepare.click();
    await line('Preparazione in corso').waitFor();
    mode.premapStatus = 500;
    await serve({});  // the context is ready: the process goes on to the first step of its plan, and its graph is read
    await page.getByText('Contesto pronto: demo/shop · main', { exact: true }).waitFor();
    await panel('Elenco dei file').waitFor();
    await onTitle('Elenco dei file');
    assert.deepEqual(await footAt(), place);
    assert.ok(await back.isEnabled());
    await stage('Moduli').click();  // the step that shows what the pre-map found
    await panel('Moduli').waitFor();
    await onTitle('Moduli');
    // A pre-map that cannot be read says why, with Riprova; while it is read the panel waits.
    const unread = wrong('I risultati del passo non si leggono.'), provenance = page.getByRole('button', { name: 'Da dove vengono', exact: true });
    await unread.filter({ hasText: 'snapshot non leggibile' }).waitFor();
    assert.ok(await selectable(unread.getByText('snapshot non leggibile')));
    assert.equal(await provenance.count(), 0);
    mode.premapStatus = 200;
    mode.premapDelay = 1000;
    await unread.getByRole('button', { name: 'Riprova' }).click();
    await main.getByRole('progressbar', { name: 'Lettura dei risultati…' }).waitFor();
    assert.equal(await unread.count(), 0);
    await onContent();
    const tree = main.getByRole('tree', { name: 'Moduli', exact: true }), treeRow = name => tree.getByRole('treeitem', { name, exact: true });
    await tree.waitFor();
    assert.match(await keys(), /Ctrl\s*F[\s\S]*Cerca in questa vista[\s\S]*F6[\s\S]*Regione successiva/);
    mode.premapDelay = 0;
    await foot.getByText(/ · 2 gruppi nel grafo$/).waitFor();
    assert.equal((await tab('Motore').boundingBox()).y, beside);  // a count that comes moves no tab
    // Choosing a step shows it, and its title takes the focus. Going back loses nothing written; the context in use, to read and copy, is there.
    for (const name of ['Chiamate', 'Grafo finale', 'Repository']) {
      await stage(name).click();
      await panel(name).waitFor();
      await onTitle(name);
      assert.equal(await path.locator('[aria-current="step"]').count(), 1);
      assert.deepEqual(await footAt(), place);
    }
    assert.deepEqual([await address.inputValue(), /^dev/.test(await branch.innerText())], ['https://github.com/demo/shop', true]);
    // What the analysis may reach and where it runs is said with the context chosen, before any step that runs something.
    const permission = name => main.getByRole('region', { name, exact: true });
    for (const [name, text] of [['Registri di pacchetti consentiti', 'registry.npmjs.org'], ['Host approvati', 'git.example.com'], ['Host bloccati', 'tracker.example.com']]) {
      assert.ok(await selectable(permission(name).getByText(text, { exact: true })), name);
    }
    assert.match(await permission('Container').innerText(), /Il motore di Daodan\./);
    await main.getByText(/^Ogni altro host chiede la tua risposta/).waitFor();
    await main.getByText('I passi dell’analisi ripartono dal branch scelto', { exact: false }).waitFor();  // another branch says what starts again
    await branch.click();
    await page.getByRole('option', { name: /^main/ }).click();
    await forward('Continua').waitFor();  // the branch of the run in view is no new analysis
    const facts = main.getByLabel('Contesto attivo', { exact: true });
    for (const text of ['demo/shop', 'main', '1'.repeat(12), 'demo']) assert.ok(await selectable(facts.getByText(text, { exact: true })), text);
    await address.press('Enter');
    await panel('Elenco dei file').waitFor();
    await onTitle('Elenco dei file');
    // What the first steps found, each on the page of its step: the files, with how each stands,
    const table = name => main.getByRole('table', { name, exact: true }), rowsOf = name => table(name).locator('tbody').getByRole('row');
    const details = name => page.getByRole('complementary', { name, exact: true });
    const counted = text => main.getByText(text, { exact: true });
    const search = name => main.getByRole('searchbox', { name, exact: true });
    const facet = (list, value) => main.getByRole('list', { name: list, exact: true }).getByRole('button', { name: new RegExp(`^${value}`) });
    // Where the details leave a list no room beside its filters (at this width), the filters fold above it, in the pane of the list.
    const folded = (list, label) => main.getByRole('region', { name: list, exact: true }).getByRole('button', { name: label, exact: true });
    const clearFilters = main.getByRole('button', { name: 'Azzera filtri', exact: true });
    await main.getByText(/Daodan vede 3 file; 2 restano fuori\.$/).waitFor();
    assert.deepEqual((await rowsOf('File del progetto').allInnerTexts()).map(text => text.split(/\s+/).filter(Boolean)), [['README.md', '—', '3', 'Non', 'letto'],
      ['src/lib/util.ts', 'TypeScript', '12', 'Codice'], ['src/main.ts', 'TypeScript', '40', 'Codice'], ['dist/', '—', '—', 'Copie', 'di', 'librerie'], ['.env', '—', '—', 'Contengono', 'segreti']]);
    await rowsOf('File del progetto').filter({ hasText: 'src/main.ts' }).click();
    const fileDetails = details('File');
    await fileDetails.getByRole('heading', { name: 'main.ts', exact: true }).waitFor();
    assert.ok(await selectable(fileDetails.getByText('src/main.ts', { exact: true })));
    // One live region, with the name alone, which stays while what is pressed changes. Closed from within, they give the focus back.
    await page.evaluate(() => { window.liveRegion = document.querySelector('aside [aria-live="polite"]'); });
    const utilRow = rowsOf('File del progetto').filter({ hasText: 'util.ts' });
    await utilRow.click();
    await fileDetails.getByRole('heading', { name: 'util.ts', exact: true }).waitFor();
    assert.deepEqual(await page.evaluate(() => [window.liveRegion.isConnected, window.liveRegion.textContent]), [true, 'util.ts']);
    assert.equal(await fileDetails.locator('[aria-live]').count(), 1);
    await page.keyboard.press('F6');
    await page.waitForFunction(() => document.activeElement?.closest('aside'));
    await page.keyboard.press('Escape');
    await fileDetails.waitFor({ state: 'hidden' });
    assert.ok(await focused(utilRow));
    // Ctrl+F is the search of the page; what filters is said, and taken away with one press.
    await page.keyboard.press('Control+f');
    assert.ok(await focused(search('Cerca un file')));
    await search('Cerca un file').fill('SRC/main');
    await counted('1 file').waitFor();
    assert.equal(await rowsOf('File del progetto').count(), 1);
    await search('Cerca un file').fill('niente');
    await counted('Nessun file trovato').waitFor();
    await clearFilters.click();
    await counted('5 file').waitFor();
    assert.ok(await focused(search('Cerca un file')));
    assert.equal(await clearFilters.count(), 0);
    const activities = main.getByRole('button', { name: /^Attività/ }), drawer = details('Attività');
    await activities.click();  // what came out of the step, whole, with the one thing to do about it
    await drawer.getByRole('button', { name: 'Mostra gli esclusi', exact: true }).click();
    await counted('2 file').waitFor();
    await activities.click();
    await drawer.waitFor({ state: 'hidden' });
    await facet('Esito', 'Contengono segreti').click();
    await counted('1 file').waitFor();
    await clearFilters.click();
    // how the code was read, the blind spots first,
    await stage('Lettura del codice').click();
    await panel('Lettura del codice').waitFor();
    await main.getByText(/2 file di codice letti\.$/).waitFor();
    assert.match(await rowsOf('File letti').first().innerText(), /src\/main\.ts[\s\S]*Nulla trovato/);
    await activities.click();
    await drawer.getByRole('button', { name: 'Controllali', exact: true }).click();
    await counted('1 file').waitFor();
    await activities.click();
    await clearFilters.click();
    // the technologies, once each, as cards or as a list, with the file that proves each;
    await stage('Tecnologie').click();
    await panel('Tecnologie').waitFor();
    await main.getByText(/2 tecnologie riconosciute; solo 1 con la versione\.$/).waitFor();
    const card = name => main.getByRole('article', { name, exact: true });
    assert.match(await card('React').innerText(), /React\s*Versione non trovata\s*In 1 modulo/);
    assert.match(await card('node').innerText(), /node\s*Versione 24\s*In 1 modulo/);
    // A single card in a category keeps one column's width instead of stretching across the grid.
    const [reactBox, gridBox] = await Promise.all([card('React').boundingBox(), card('React').locator('..').boundingBox()]);
    assert.ok(reactBox.width < gridBox.width / 2, `single technology card stretched: ${reactBox.width} of ${gridBox.width}`);
    // A technology (and a file with a language mark) asks for its logo, and keeps its icon where none comes; a toolchain has none to ask for.
    await card('React').locator('img').waitFor({ state: 'detached' });
    assert.deepEqual(await Promise.all(['React', 'node'].map(name => card(name).locator('svg').count())), [1, 1]);
    assert.deepEqual([...new Set(markRequests)].sort(), ['?id=react&token=test', '?id=typescript&token=test']);
    await card('React').getByRole('button', { name: 'React', exact: true }).click();
    await details('Tecnologia').getByRole('heading', { name: 'React', exact: true }).waitFor();
    assert.match(await details('Tecnologia').innerText(), /Categoria\s*framework[\s\S]*Versione\s*Non trovata[\s\S]*Usata in\s*web[\s\S]*package\.json:12/);
    await folded('Tecnologie', 'Filtri').click();  // they open in place, and stay open while the details are
    await facet('Categoria', 'Toolchain').click();
    await card('React').waitFor({ state: 'detached' });
    await counted('1 tecnologia').waitFor();
    await facet('Categoria', 'Toolchain').click();  // the same again: no filter
    await card('React').waitFor();
    const layout = name => main.getByRole('group', { name: 'Come si vedono' }).getByRole('button', { name, exact: true });
    await layout('Elenco').click();
    await table('Tecnologie').waitFor();
    assert.equal(await main.getByRole('article').count(), 0);
    await facet('Categoria', 'Framework').click();
    // and the modules, whose tree filters what they depend on. A page leaves with its details; what filters it, and the layout, are kept.
    await stage('Moduli').click();
    await panel('Moduli').waitFor();
    await details('Tecnologia').waitFor({ state: 'hidden' });
    await page.reload();
    await stage('Tecnologie').click();
    await counted('1 tecnologia').waitFor();
    assert.equal(await rowsOf('Tecnologie').count(), 1);
    await clearFilters.click();
    await layout('Griglia').click();
    await card('node').waitFor();
    await stage('Moduli').click();
    await panel('Moduli').waitFor();
    await main.getByText(/2 moduli e 2 dipendenze\. Manca una versione precisa\.$/).waitFor();
    const dependency = name => rowsOf('Dipendenze').filter({ hasText: name });
    assert.match(await dependency('left-pad').innerText(), /left-pad\s+web\s+\^1\.3\.0\s+—\s+—\s+runtime/);
    assert.match(await dependency('tiny').innerText(), /tiny\s+web\s+—\s+2\.0\.1\s+—\s+npm/);
    await dependency('tiny').click();
    await details('Dipendenza').getByRole('heading', { name: 'tiny', exact: true }).waitFor();
    assert.match(await details('Dipendenza').innerText(), /Versione risolta\s*2\.0\.1\s*Letta in\s*package-lock\.json\s*Versione installata\s*Non nota\s*Relazione\s*Transitiva/);
    const chosen = name => tree.getByRole('treeitem', { name, exact: true, selected: true });
    await folded('Dipendenze', 'Moduli').click();  // beside the details the tree folds above the list, as it is
    for (const name of ['web', 'api']) await treeRow(name).waitFor();  // the first level is open
    await chosen('Tutti i moduli').waitFor();
    await treeRow('api').press('Enter');
    await details('Modulo').getByRole('heading', { name: 'api', exact: true }).waitFor();
    assert.match(await details('Modulo').innerText(), /Tipo\s*npm[\s\S]*Stato\s*Dedotto[\s\S]*Cartella\s*server[\s\S]*Dipendenze\s*0/);
    await counted('0 dipendenze di api').waitFor();
    await counted('Nessuna dipendenza').waitFor();
    await page.keyboard.press('Escape');  // the filter stays
    await details('Modulo').waitFor({ state: 'hidden' });
    await chosen('api').waitFor();
    await page.reload();
    await chosen('api').waitFor();
    assert.equal(await details('Modulo').count(), 0);
    await treeRow('web').click();
    await counted('2 dipendenze di web').waitFor();
    await details('Modulo').getByRole('heading', { name: 'web', exact: true }).waitFor();
    await folded('Dipendenze', 'Moduli').click();  // its details are beside it: the tree is folded above the list again
    await treeRow('Tutti i moduli').click();
    await counted('2 dipendenze').waitFor();
    await details('Modulo').waitFor({ state: 'hidden' });
    // Where it comes from; Escape closes it, and the focus stays on its button.
    await activities.click();
    await drawer.waitFor();
    await provenance.click();
    const origin = details('Da dove vengono i moduli');
    await origin.waitFor();
    assert.match(await origin.innerText(), /Commit\s*1{12}[\s\S]*File\s*3[\s\S]*Moduli\s*2[\s\S]*Dipendenze\s*2/);
    await page.keyboard.press('Escape');
    await origin.waitFor({ state: 'hidden' });
    const treeSearch = search('Cerca una dipendenza');
    // The foot goes on and back, and Enter on the step goes on: it has the focus as the step opens.
    await forward('Continua').click();
    await panel('Chiamate').waitFor();
    await onTitle('Chiamate');
    await back.click();
    await panel('Moduli').waitFor();
    await onTitle('Moduli');
    await page.keyboard.press('Enter');
    await panel('Chiamate').waitFor();
    await onTitle('Chiamate');
    await stage('Moduli').press('Enter');
    await panel('Moduli').waitFor();
    await onTitle('Moduli');
    // The screens are places: by a press, by Tab and Enter, by their commands.
    await tab('Grafo').click();
    await screen('Grafo');
    assert.deepEqual([await tab('Grafo').getAttribute('aria-current'), await tab('Analisi').getAttribute('aria-current')], ['page', null]);
    assert.equal((await tab('Motore').boundingBox()).y, beside);  // nor does the choice of one
    assert.ok(await focused(tab('Grafo')));  // a tab keeps the focus; a command takes it to the content
    await tab('Grafo').press('Shift+Tab');
    await page.waitForFunction(() => document.activeElement?.textContent === 'Analisi');
    await page.keyboard.press('Enter');
    await screen('Analisi');
    for (const [command, name] of [['Vai a Motore e domande', 'Motore'], ['Vai al Grafo', 'Grafo'], ['Vai ad Analisi', 'Analisi']]) {
      await choose(command);
      await screen(name);
      await palette.waitFor({ state: 'detached' });
      await onContent();
    }
    await panel('Moduli').waitFor();  // the step is where it was left
    // No word of the code is on a step: what the server says (causes, remedies, the names of its tools) is shown as data, so the
    // names of the fixture's tools are taken out first. A regular expression on the visible text, which has no grammar.
    const tools = [...new Set(plan.actions.flatMap(action => [...(action.tools ?? []), action.id.split(':').slice(1).join(':')]).filter(Boolean))];
    for (const name of STEPS) {
      await stage(name).click();
      await panel(name).waitFor();
      const shown = tools.reduce((text, tool) => text.replaceAll(tool, ''), await page.locator('body').innerText());
      assert.doesNotMatch(shown, /pre-?mappa|\b(scan|stack|analyze|analyzer)\b/i, name);
    }
    // Ctrl+F on a step with no search says so; F6 and Shift+F6 go from a region to the next; the skip link goes to the content.
    await stage('Repository').click();
    await page.keyboard.press('Control+f');
    await page.getByText('Questa vista non ha una ricerca.').waitFor();
    await tab('Analisi').focus();
    await page.keyboard.press('F6');
    assert.ok(await inMain());
    await page.keyboard.press('Shift+F6');
    assert.ok(await tab('Analisi').evaluate(el => el.closest('nav').contains(document.activeElement)));
    await page.getByRole('link', { name: 'Vai al contenuto' }).press('Enter');
    await onContent();
    // A server that cannot be reached is said on every screen, until it answers.
    const unreachable = wrong('Server non raggiungibile.');
    await page.evaluate(() => window.failServer('il run non si legge'));
    await unreachable.waitFor();
    assert.match(await unreachable.innerText(), /Errore[\s\S]*Server non raggiungibile\.[\s\S]*il run non si legge/);
    assert.ok(await selectable(unreachable.getByText('il run non si legge')));
    await line('Server non raggiungibile').waitFor();
    assert.match(await foot.innerText(), /Server non raggiungibile · Motore: Claude Code/);
    for (const name of ['Motore', 'Codice', 'Grafo', 'Panoramica', 'Analisi']) {
      await tab(name).click();
      await screen(name);
      await unreachable.waitFor();
    }
    await serve({});
    await unreachable.waitFor({ state: 'detached' });
    await line('Analisi completata').waitFor();
    // Where the person was looking is kept.
    await stage('Repository').click();
    await tab('Motore').click();
    await page.reload();
    await screen('Motore');
    await tab('Analisi').click();
    await panel('Repository').waitFor();
    assert.equal(await address.inputValue(), 'https://github.com/demo/shop');
    // Its run is in view: the address is not checked again to go on, and its branches are read to choose another.
    await forward('Continua').waitFor();
    assert.deepEqual([await branch.isDisabled(), await branch.innerText()], [true, `main · ${'1'.repeat(12)}`]);
    await main.getByRole('button', { name: 'Cambia branch', exact: true }).click();
    await branch.and(page.locator(':enabled')).waitFor();
    await onContent();  // the button has gone
    await forward('Continua').waitFor();
    // A narrow window: the places are a rail, then a drawer, and the path is a disclosure above the step.
    await page.setViewportSize({ width: 700, height: 820 });
    await tab('Analisi').waitFor();
    assert.ok(await fits());
    const pathButton = main.getByRole('button', { name: /^Percorso di analisi/ });
    await pathButton.click();
    await stage('Repository').waitFor();
    await pathButton.click();
    assert.ok(await fits());
    await page.setViewportSize({ width: 390, height: 820 });
    const menu = page.getByRole('button', { name: 'Apri il menu', exact: true });
    const pick = async name => { await menu.click(); const open = page.getByRole('dialog', { name: 'Viste' }); await open.getByRole('button', { name: new RegExp(`^${name}`) }).click(); await open.waitFor({ state: 'detached' }); };
    await pick('Motore');
    await screen('Motore');
    assert.ok(await fits());
    await pick('Analisi');
    await panel('Repository').waitFor();
    await main.getByText('Scelta della repository', { exact: true }).waitFor();
    assert.ok(await fits());
    const narrowPlace = await footAt();
    const onward = async names => {
      for (const name of names) {
        await forward('Continua').click();
        await panel(name).waitFor();
        await onTitle(name);
        await main.getByText(`Passo ${STEPS.indexOf(name)} di ${STEPS.length - 1}`, { exact: true }).waitFor();
        assert.deepEqual([await fits(), await footAt()], [true, narrowPlace]);
      }
    };
    await onward(STEPS.slice(1, 5));
    await page.keyboard.press('Control+f');  // the search of the page
    await treeSearch.and(page.locator(':focus')).waitFor();
    await onward(STEPS.slice(5));
    for (const name of STEPS.slice(0, -1).reverse()) {
      await back.click();
      await panel(name).waitFor();
      await onTitle(name);
    }
    await page.keyboard.press('Control+f');  // a step with no search says so
    await page.getByText('Questa vista non ha una ricerca.').waitFor();
    // What had the focus goes with the column: the content takes it.
    await page.setViewportSize({ width: 1280, height: 850 });
    await stage('Moduli').click();
    await panel('Moduli').waitFor();
    await stage('Moduli').focus();
    await page.setViewportSize({ width: 390, height: 820 });  // as a zoom does
    await main.getByText(`Passo 4 di ${STEPS.length - 1}`, { exact: true }).waitFor();
    await onContent();
    await page.setViewportSize({ width: 1280, height: 850 });
    await stage('Moduli').waitFor();
  }

  // ticket 21: the run and the synthesis
  {
    const tab = name => page.getByRole('navigation', { name: 'Viste', exact: true }).getByRole('button', { name: new RegExp(`^${name}`) });
    const screen = name => page.getByRole('main', { name, exact: true }).waitFor();
    const run = stepPanel('Chiamate'), synthesis = stepPanel('Grafo finale');
    const button = (where, name) => where.getByRole('button', { name, exact: true });
    const alertIn = (where, text) => where.getByRole('alert').filter({ hasText: text });
    const says = (where, text) => where.getByText(text, { exact: typeof text === 'string' }).waitFor();  // a note's title follows its tone's word: a pattern
    const detail = name => page.getByRole('complementary', { name, exact: true });
    const group = detail('Dettaglio del gruppo'), groupIs = name => group.getByRole('heading', { name, exact: true }).waitFor();
    const notices = page.getByRole('status', { name: 'Notifiche', exact: true });
    const serve = patch => page.evaluate(state => window.setServerState(state), patch);
    const map = mapped => page.evaluate(state => window.setMapState(state), mapped);
    const send = events => page.evaluate(list => window.sendEvents(list), events);
    const closeNotice = async text => {
      await page.getByRole('button', { name: `Chiudi la notifica: ${text}`, exact: true }).click();
      await notices.getByText(text, { exact: true }).waitFor({ state: 'detached' });
    };
    const linesOf = text => text.split('\n').map(part => part.trim()).filter(Boolean);
    const at = '2026-11-24T10:00:00Z';
    await tab('Analisi').click();
    await stage('Chiamate').click();
    await run.waitFor();
    // A step that is over: its state, what it does, and its actions with where they run. What it leads to is in the action bar.
    await says(run, 'Completata');
    await says(run, 'Collega ogni chiamata alla funzione o alla rotta che raggiunge.');
    // What was done in it is in the details, with its events.
    const activity = detail('Attività'), tasks = main.getByRole('button', { name: /^Attività/ });
    await tasks.click();
    const actions = activity.getByRole('list', { name: 'Azioni del passo', exact: true });
    assert.match(await actions.innerText(), /Chiamate: go[\s\S]*Nel container[\s\S]*Fatta[\s\S]*Chiamate: python/);
    await tasks.and(page.locator('[aria-pressed="true"]')).waitFor();
    await says(activity, 'Nessun evento ancora.');  // the step's own events
    await forward('Continua').waitFor();
    // A run under way: the progress of a step, the cause of one that failed, the percent, the events to read and copy.
    mode.machine = { state: 'on', busy: true, quiet: 200, analysis: true, containers: [  // what its container does: the machine is read while the step runs
      { name: 'daodan-0123456789ab', role: 'phase', phase: 'prepare', state: 'running', image: 'python:3.13', since: null, readable: true,
        cpu: 0, memory_used: '3.3GiB / 8GiB', network: '1.2GB / 3MB', disk: '2.5GB / 1.1GB' }] };
    await serve({ run: { pass: { state: 'running' }, progress: { step: 'link_calls', analyzer: 'pyright', done: 1, total: 4 }, plan } });
    await send([
      { kind: 'step.started', step: 'recognize_stack', message: '', at }, { kind: 'step.finished', step: 'recognize_stack', message: '', at },
      { kind: 'step.started', step: 'link_calls', message: '', data: { inputs: ['modules.json'] }, at },
    ]);
    await step('Chiamate').getByText('In corso · 1/4', { exact: true }).waitFor();  // the path says how far the step under way is
    const doing = run.getByRole('progressbar', { name: 'Azione in corso', exact: true });  // and the step, which action
    assert.equal(await doing.getAttribute('aria-valuetext'), 'In corso');  // 1 of 4 is of the step's actions, and its tool counts nothing
    await run.getByText('Chiamate: go', { exact: true }).first().waitFor();
    const work = run.getByRole('list', { name: 'Container al lavoro', exact: true });
    assert.match(await work.innerText(), /Preparazione di strumenti e dipendenze[\s\S]*CPU 0%[\s\S]*Scaricati 1\.2GB[\s\S]*Scritti su disco 1\.1GB/);
    await says(run, 'Fermo da 3 min');  // a long step told from a stuck one
    await says(run, 'CPU, rete e disco sono fermi.');
    mode.machine = { ...mode.machine, quiet: 0 };
    await says(run, 'Sta lavorando');
    mode.machine = null;
    // What the tool in the container counts takes the bar, as finely as it gives it: of the whole, with the percentage, or so far.
    const far = async (within, value, now) => {
      await serve({ run: { pass: { state: 'running' }, progress: { step: 'link_calls', analyzer: 'pyright', done: 1, total: 4, within }, plan } });
      await run.locator(`[role="progressbar"][aria-valuetext="${value}"]`).waitFor();
      assert.deepEqual([await doing.count(), await doing.getAttribute('aria-valuenow')], [1, now]);
      if (within) await says(run, 'web · Ricerca delle chiamate nel codice');
    };
    await far({ phase: 'execute', root: 'web', unit: 'tests', done: 612, total: 1840 }, '612 di 1840 test, 33%', '33');
    await says(run, '612 di 1840 test, 33%');
    await far({ phase: 'execute', root: 'web', unit: 'targets', done: 142 }, '142 target finora', null);
    await far(undefined, 'In corso', null);
    assert.match(await actions.innerText(), /Chiamate: python[\s\S]*no container engine answers · Rimedio: run the analysis on Windows with WSL 2[\s\S]*Non possibile/);
    await says(run, /1 azione non conclusa: il risultato è parziale\.$/);  // what the step cannot do, a fact of it: a note's title follows its tone's word
    await forward('Continua').and(page.locator(':enabled')).waitFor();  // a step goes on to the next one, under way or not
    const log = activity.getByRole('list', { name: 'Ultimi eventi', exact: true }).getByRole('listitem');
    assert.equal(await log.count(), 1);  // the events of the step alone: the journal is its chronicle, the plan says how it is
    assert.match(await log.first().innerText(), /Chiamate · avviato[\s\S]*Legge: modules\.json/);
    assert.ok(await selectable(log.first().getByText('Legge: modules.json', { exact: true })));
    await send(Array.from({ length: 9 }, (_, n) => ({ kind: 'log', step: 'link_calls', level: 'info', message: `nota ${n}`, at })));
    await activity.getByText('nota 8', { exact: true }).waitFor();
    assert.equal(await log.count(), 8);
    assert.match(await log.first().innerText(), /nota 8/);  // the newest first
    await button(activity, 'Altri 2 eventi').click();
    const others = activity.getByRole('list', { name: 'Altri 2 eventi', exact: true }).getByRole('listitem');
    await others.first().waitFor();
    assert.deepEqual((await others.allInnerTexts()).map(text => linesOf(text)[0]), ['Chiamate · nota', 'Chiamate · avviato']);
    // Each step has its own: what was noted of the entry points is under theirs, with the title of the step.
    await stage('Punti di ingresso').click();
    const entries = stepPanel('Punti di ingresso');
    await entries.waitFor();
    await activity.waitFor({ state: 'hidden' });  // the details were of the other step
    await says(entries, 'Il passo non è ancora concluso');
    await send([
      { kind: 'step.finished', step: 'link_calls', message: '', at },
      { kind: 'step.started', step: 'find_entry_points', message: '', at },
      { kind: 'log', level: 'error', step: 'find_entry_points', message: 'x', data: { cause: 'manifest illeggibile' }, at },
      { kind: 'step.finished', step: 'find_entry_points', message: '', at },
    ]);
    await serve({ run: fresh.run });
    await stageSays('Punti di ingresso', 'completato');
    await entries.getByText(/2 punti di ingresso in 2 moduli\.$/).waitFor();
    await entries.getByRole('table', { name: 'Punti di ingresso', exact: true }).getByText('/orders', { exact: true }).click();
    assert.match(await detail('Punto di ingresso').innerText(), /rotta · POST[\s\S]*save[\s\S]*server\/orders\.ts:12[\s\S]*api/);
    await tasks.click();
    assert.match(await activity.getByRole('list', { name: 'Ultimi eventi', exact: true }).getByRole('listitem').filter({ hasText: 'Punti di ingresso · nota' }).innerText(), /Errore/);
    await stage('Chiamate').click();
    await run.waitFor();
    // The run is over with a step that failed; a pass that could not go says why, and one that failed is tried again.
    await serve({ run: { pass: { state: 'unavailable', reason: 'nessun container' } } });
    await alertIn(run, 'Il passaggio che rifinisce il grafo delle chiamate non è disponibile.').filter({ hasText: 'nessun container' }).waitFor();
    assert.equal(await run.count(), 1);  // the end does not take the step away
    await serve({ run: { pass: { state: 'failed', reason: 'memoria' }, plan: failing('link_calls') } });
    await alertIn(run, 'Il passo non è riuscito.').filter({ hasText: 'Non riuscita · memoria' }).waitFor();
    const pass = alertIn(run, 'Il passaggio che rifinisce il grafo delle chiamate non è riuscito.');
    assert.match(await pass.innerText(), /Errore[\s\S]*memoria/);
    // The analysis is made again from any step, and from any screen; while it runs its button stays, off.
    const again = button(main, 'Rianalizza');
    await again.click();
    await notices.getByText('il server ha risposto 404', { exact: true }).waitFor();  // the fixture has no answer to it
    await closeNotice('il server ha risposto 404');
    await choose('Rianalizza');
    await notices.getByText('il server ha risposto 404', { exact: true }).waitFor();
    await closeNotice('il server ha risposto 404');
    await line('Analisi incompleta').waitFor();
    await serve({ run: { pass: { state: 'running' }, plan } });
    await page.waitForFunction(() => [...document.querySelectorAll('main button')].some(one => one.textContent === 'Rianalizza' && one.disabled));
    // turned off with the machine it is over, and is made again from here
    await serve({ run: { pass: { state: 'stopped' }, plan: failing('link_calls', 'the analysis was stopped: the person turned the Linux machine off') } });
    await line('Analisi fermata').filter({ hasText: 'Per rifarla premi «Rianalizza»' }).waitFor();
    await says(run, /Il passo è stato fermato\.$/);
    assert.equal(await alertIn(run, 'Il passo non è riuscito.').count(), 0);
    assert.ok(await again.isEnabled());
    await serve({ run: { pass: { state: 'failed', reason: 'memoria' }, plan: failing('link_calls') } });
    await page.reload();
    await run.waitFor();
    // The command of an app, from its action: a port that is no port is said, and nothing is sent; once the server has it, it is said
    // and the window closes.
    await stage('Esecuzione').click();
    const exploring = stepPanel('Esecuzione');
    await exploring.waitFor();
    // The commands found, by module: each slot arrives with its best one picked, and the button runs again what is picked.
    const found = exploring.getByRole('region', { name: 'Comandi da eseguire', exact: true });
    await found.getByRole('region', { name: 'web', exact: true }).getByRole('radiogroup', { name: 'Avvio dell’app in web', exact: true })
      .getByRole('radio', { name: /^start\s*File del progetto: web\/package\.json#scripts\.start · porta 3000$/, checked: true }).waitFor();
    await found.getByRole('radiogroup', { name: 'Esecuzione dei test in api: pytest', exact: true })
      .getByRole('radio', { name: /^pytest -x\s*Proposto dall’assistente$/, checked: false }).waitFor();
    // Command variables (`T3.B.35`): profile switch and per-variable dropdown inside the web start card.
    const webCard = found.getByRole('region', { name: 'web', exact: true });
    await webCard.getByRole('group', { name: 'Profilo variabili: Avvio dell’app in web', exact: true })
      .getByRole('button', { name: 'CI', exact: true, pressed: true }).waitFor();
    await webCard.getByRole('combobox', { name: 'Variabile DATABASE_URL: Avvio dell’app in web', exact: true }).waitFor();
    // What a start lacks, before it runs: the state is the picked start's, and a port typed in the list settles the doubt.
    await found.getByText('Avvii: 1 pronto.', { exact: true }).waitFor();
    await webCard.getByText('dev', { exact: true }).click();
    await webCard.getByText('Da verificare', { exact: true }).waitFor();
    await webCard.getByText(/^Il comando non la dichiara\./).waitFor();
    const startPort = webCard.getByRole('textbox', { name: 'Porta: Avvio dell’app in web', exact: true });
    await startPort.fill('70000');
    await alertIn(webCard, 'La porta è un numero da 1 a 65535.').waitFor();
    await startPort.fill('5173');
    await startPort.blur();  // said again once the field is left, so that it does not move while the person types
    await webCard.getByText('Pronto', { exact: true }).waitFor();
    await startPort.fill('');
    // A file its manifests name is chosen here; the control that takes the place of the one used has the focus.
    await webCard.locator('input[type="file"]').setInputFiles({ name: 'k.pem', mimeType: 'application/x-pem-file', buffer: Buffer.from('chiave') });
    const takeAway = webCard.getByRole('button', { name: 'Togli il file /keys/public.pem: Avvio dell’app in web', exact: true });
    await takeAway.waitFor();
    assert.ok(await takeAway.evaluate(control => control === document.activeElement));
    await takeAway.click();
    await webCard.getByRole('button', { name: /^Scegli il file \/keys\/public\.pem: Avvio dell’app in web$/ }).waitFor();
    await webCard.getByText('start', { exact: true }).click();
    await button(found, 'Esegui di nuovo (3)').waitFor();  // this analysis ran them: nothing is left to skip
    assert.equal(await button(found, 'No, salta').count(), 0);
    await tasks.click();
    await button(activity, 'Comando: Esplorazione dell’app in web').click();
    const commands = page.getByRole('dialog', { name: 'Comandi del progetto', exact: true });
    await says(commands, 'Nessun comando impostato o proposto per questo progetto.');
    await commands.getByRole('textbox', { name: 'Comando', exact: true }).fill('npm\nrun\ndev');
    const port = commands.getByRole('textbox', { name: 'Porta', exact: true });
    await port.fill('0');
    await alertIn(commands, 'La porta è un numero da 1 a 65535.').waitFor();
    assert.ok(await button(commands, 'Imposta il comando').isDisabled());
    await port.fill('5173');
    await button(commands, 'Imposta il comando').click();
    await commands.waitFor({ state: 'hidden' });
    assert.deepEqual(commandRequests, [{ action: 'set', command: { kind: 'starts', root: 'web', argv: ['npm', 'run', 'dev'], port: 5173 } }]);
    await page.getByRole('status').filter({ hasText: 'Comando impostato: Avvio dell’app in web. Entra nell’elenco dei comandi da eseguire: gira quando lo avvii, nel container.' }).waitFor({ state: 'attached' });
    assert.equal(await notices.getByText(/^Comando impostato/).count(), 0);  // it does not float over the page
    await stage('Chiamate').click();
    await run.waitFor();
    // The graph of step 8: the canvas lays it out; a thing chosen is in the details, and goes to the graph.
    await stage('Grafo finale').click();
    await synthesis.waitFor();
    assert.equal(await synthesis.getByRole('link', { name: 'Apri l’esploratore', exact: true }).getAttribute('href'), '/?token=test&run=demo');
    const canvas = synthesis.getByRole('group', { name: 'Costruzione del grafo', exact: true });
    const thing = name => canvas.getByRole('button', { name: new RegExp(`^${name},`) });
    await button(canvas, 'Client, 1 file · confermato').waitFor();
    await button(canvas, 'Server, 6 file · confermato').waitFor();
    assert.equal(await canvas.getByRole('button', { name: /^Apri / }).count(), 0);  // nothing opens in the preview
    assert.match(await page.getByRole('list', { name: 'Tipi di nodo e di linea', exact: true }).innerText(),
      /Relazioni\s*1[\s\S]*Osservata in esecuzione\s*1[\s\S]*Prova insufficiente\s*2/);
    await thing('Client').click();
    await groupIs('Client');
    assert.match(await group.innerText(), /Cartella del grafo di questo run\.[\s\S]*Responsabilità non descritta nel grafo\.[\s\S]*1 file · confermato · commit 1{12}[\s\S]*Apri nel grafo/);
    await thing('Client').and(page.locator('[aria-current="true"]')).waitFor();
    await page.keyboard.press('Escape');
    await group.waitFor({ state: 'hidden' });
    await canvas.locator('[aria-current]').waitFor({ state: 'detached' });
    await thing('Client').focus();
    await page.keyboard.press('ArrowRight');
    await page.waitForFunction(() => document.activeElement?.getAttribute('aria-label')?.startsWith('Server,'));
    await page.keyboard.press('Enter');
    await groupIs('Server');
    await button(group, 'Apri nel grafo').click();
    await screen('Grafo');
    await onContent();
    await groupIs('Server');  // on the graph, the details of the group it was pressed for
    await group.getByText('ZAP · Analisi passiva completa · medio 1', { exact: true }).waitFor();
    await group.getByText('ZAP 10020-1 · Anti-clickjacking Header · rischio medio · GET /', { exact: true }).waitFor();
    assert.equal(await button(group, 'Apri nel grafo').count(), 0);
    await tab('Analisi').click();
    await group.waitFor({ state: 'hidden' });
    // The links, under the step of the calls: a refusal is a notice that stays; the search is busy, and a note whose tone changes does
    // not take the focus.
    await stage('Chiamate').click();
    await run.waitFor();
    const find = button(run, 'Collega le chiamate');
    await says(run, /^Non ancora collegate/);
    mode.linkStatus = 500;
    await find.click();
    const refused = notices.getByText('collegamento non riuscito', { exact: true });
    await refused.waitFor();
    assert.match(await notices.innerText(), /Errore/);
    await page.waitForTimeout(6500);
    assert.equal(await refused.count(), 1);
    await closeNotice('collegamento non riuscito');
    mode.linkStatus = 200;
    await find.focus();
    await serve({ links: { state: 'running' } });
    await busyNow(find);
    await serve({ links: { state: 'failed', cause: 'nessuna regola' } });
    await alertIn(run, 'Chiamate fra i moduli').filter({ hasText: 'Non collegate. nessuna regola' }).waitFor();
    assert.ok(await focused(find));
    await serve({ engine: { engine: null, engines: ['claude_code'] } });
    await says(run, /Scegli e salva prima un motore\.$/);
    assert.ok(await find.isDisabled());
    await button(run, 'Scegli il motore').click();
    await screen('Motore');
    await onContent();
    await forward('Torna al passo').click();  // the engine leads back to the step that asked for it
    await run.waitFor();
    await onContent();
    await tab('Motore').click();
    await screen('Motore');
    assert.equal(await forward('Torna al passo').count(), 0);
    await tab('Analisi').click();
    await serve({});
    // New links are a new graph: one that cannot be read says why, and is asked again.
    mode.graphStatus = 500;
    await serve({ links: { state: 'done', routes: { called: 1, offered: 2, linked: 1 }, gaps: 0 } });
    await says(run, /1 chiamata, 2 rotte, 1 collegata, 0 informazioni mancanti\.$/);
    await says(run, /1 chiamata non è collegata\.$/);
    await run.getByRole('list', { name: 'Chiamate non collegate', exact: true }).getByText('nessun modulo offre questa rotta', { exact: true }).click();
    await detail('Chiamata non collegata').getByText('web/api.ts::load', { exact: true }).waitFor();
    await button(run, 'Riprova a collegarle').waitFor();
    await stage('Grafo finale').click();
    await synthesis.waitFor();
    const unread = alertIn(synthesis, 'Grafo non disponibile.');
    assert.match(await unread.innerText(), /grafo non letto/);
    assert.equal(await canvas.count(), 0);
    mode.graphStatus = 200;
    await button(unread, 'Riprova').click();
    await thing('Client').waitFor();
    assert.ok(await inMain());
    await stage('Chiamate').click();
    await run.waitFor();
    // The map of the system: a note whose tone changes is drawn anew, so it is announced.
    const partialMap = { state: 'incomplete', cause: 'the recorded map still has stale or incomplete records',
      needs_review: { nodes: { count: 2, ids: ['a', 'b'] }, flows: { count: 1, ids: ['c'] }, refused_proposals: { count: 1, ids: ['request:d'] } } };
    await map(partialMap);
    const partial = alertIn(run, 'Mappa del sistema parziale');
    assert.match(await partial.innerText(), /2 nodi, 1 flusso, 1 proposta rifiutata[\s\S]*revisione precedente/);
    await partial.evaluate(el => { window.partialNote = el; });
    await map({ state: 'failed', cause: 'motore fermo' });
    await alertIn(run, 'Mappatura del sistema interrotta').filter({ hasText: 'motore fermo' }).waitFor();
    assert.equal(await page.evaluate(() => window.partialNote.isConnected), false);
    await map({ state: 'done' });
    await says(run, /Mappa del sistema registrata/);
    assert.equal(await run.getByRole('alert').count(), 0);
    // The synthesis, under the last step: the paths by entry, a page at a time, and the writes without an entry.
    await stage('Grafo finale').click();
    await synthesis.waitFor();
    await onTitle('Grafo finale');
    assert.equal(await synthesis.getByRole('link', { name: 'Apri l’esploratore', exact: true }).getAttribute('href'), '/?token=test&run=demo');
    const show = name => synthesis.getByRole('group', { name: 'Che cosa mostra' }).getByRole('button', { name, exact: true }).click();
    await show('Percorsi');
    const paths = synthesis.getByRole('region', { name: 'Percorsi per ingresso', exact: true });
    await says(paths, 'Nessun ingresso classificato per questo snapshot.');
    mode.pathsClassified = true;
    await map({ state: 'done', discovery: { count: 2, effect_coverage: { without_entry: 2 } } });
    await says(paths, '2 scritture senza un percorso provato da un ingresso.');
    await says(paths, 'Ingressi 1–1 di 2');
    await paths.getByRole('button', { name: /^Salva ordine/ }).click();
    await says(paths, 'store:ordini');
    await says(paths, 'Effetto');
    assert.ok(await focused(paths));  // what was pressed has gone with its page
    assert.match(await paths.innerText(), /Evento\s+onClick · azione\s+Gestore\s+ui\.ts::save\s+Ingresso\s+ui\.ts:4/);
    await button(paths, 'Passaggi successivi').click();
    await says(paths, 'Destinazione non provata');
    assert.ok(await focused(paths));
    assert.match(await paths.innerText(), /Passaggio 2[\s\S]*Informazione mancante[\s\S]*destinazioni in conflitto/);
    await button(paths, 'Passaggi precedenti').click();
    await says(paths, 'store:ordini');
    await button(paths, 'Torna agli ingressi').click();
    await button(paths, 'Ingressi successivi').click();
    await paths.getByRole('button', { name: /^Annulla ordine/ }).waitFor();
    await button(paths, 'Ingressi precedenti').click();
    await paths.getByRole('button', { name: /^Salva ordine/ }).waitFor();
    await button(paths, 'Scritture senza ingresso').click();
    await says(paths, 'store:registro');
    assert.match(await paths.innerText(), /2 di 3 scritture[\s\S]*Le prove si fermano in ui\.ts:8\./);
    mode.pathsBroken = true;  // a page that cannot be read says why, and is asked again
    await button(paths, 'Scritture successive').click();
    await alertIn(paths, 'Percorsi non disponibili.').filter({ hasText: 'percorsi non letti' }).waitFor();
    mode.pathsBroken = false;
    await button(paths, 'Riprova').click();
    await says(paths, 'store:audit');
    assert.ok(await focused(paths));
    await button(paths, 'Torna agli ingressi').click();
    await paths.getByRole('button', { name: /^Salva ordine/ }).waitFor();
    // What the graph holds and what is missing, in words beside the title; whole, with what is not sure and where to start, in the drawer.
    await says(synthesis, /Il grafo ha 2 cartelle e 4 relazioni: 2 incerte, \d+ informazioni mancanti\.$/);
    await tasks.click();
    await button(activity, 'Vedi che cosa manca').click();
    const missing = synthesis.getByRole('table', { name: 'Che cosa manca', exact: true });
    await missing.getByText('how much a run downloads is not known before it runs: no source gives its size', { exact: true }).click();  // the plan's, as data
    await detail('Informazione mancante').getByRole('heading', { name: 'Dimensione dei download', exact: true }).waitFor();
    await page.keyboard.press('Escape');
    await detail('Informazione mancante').waitFor({ state: 'hidden' });
    await show('Grafo');
    await tasks.click();
    await activity.getByRole('list', { name: 'Collegamenti incerti', exact: true }).getByRole('button', { name: /^Client → Server/ }).first().click();
    await detail('Relazione incerta').getByText(/si vede quando il programma gira/).waitFor();
    await page.keyboard.press('Escape');
    await detail('Relazione incerta').waitFor({ state: 'hidden' });
    // Its relations as a list, in place of the drawing, each with what proves it.
    await button(synthesis, 'Elenco delle relazioni').click();
    const listed = synthesis.getByRole('table', { name: 'Relazioni', exact: true });
    assert.match(await listed.innerText(), /Client\s+Server\s+1 chiamata\s+dal codice/);
    await listed.locator('tbody').getByRole('row').filter({ hasText: 'osservata in esecuzione' }).first().click();
    await detail('Relazione').or(detail('Relazione incerta')).getByText('Client/file0.ts:3', { exact: true }).or(page.getByText('Mostra nel grafo', { exact: true })).first().waitFor();
    await page.keyboard.press('Escape');
    await button(synthesis, 'Elenco delle relazioni').click();
    await thing('Client').waitFor();
    // The graph alone in the window: no path, no status, no foot; Escape gives them back.
    const room = async () => { const box = await canvas.boundingBox(); return box.width * box.height; };
    const before = await room();
    await button(synthesis, 'Grafo a tutta finestra').click();
    await path.waitFor({ state: 'detached' });
    assert.deepEqual([await footBar.count(), (await room()) > before * 1.2], [0, true]);
    await page.keyboard.press('Escape');
    await path.waitFor();
    await tasks.click();
    await map(partialMap);
    await activity.getByText(/Mappa del sistema parziale$/).waitFor();
    await map({ state: 'done' });
    await activity.getByText(/Mappa del sistema registrata$/).waitFor();
    assert.equal(await page.getByText('Mappa del sistema parziale').count(), 0);
    await button(activity, 'Provenienza').click();
    const provenance = detail('Provenienza del grafo');
    await provenance.waitFor();
    assert.match(await provenance.innerText(), /Repository\s+demo\/shop[\s\S]*Cartelle \/ relazioni\s+2 \/ 4[\s\S]*Passaggio del grafo\s+completato[\s\S]*Limiti dichiarati/);
    await page.keyboard.press('Escape');
    await provenance.waitFor({ state: 'hidden' });
    await tasks.click();
    const largest = activity.getByRole('list', { name: 'Da dove cominciare', exact: true }).getByRole('button');
    assert.match((await largest.allInnerTexts()).join('\n'), /Server[\s\S]*6 file · confermato[\s\S]*Client/);
    await largest.first().click();
    await screen('Grafo');
    await groupIs('Server');
    await onContent();
    await tab('Analisi').click();
    await synthesis.waitFor();
    await forward('Continua').click();
    const security = stepPanel('Sicurezza dipendenze');
    await security.getByText('Copertura parziale').waitFor();
    await security.getByText('npm · lib-ciao@20.1.7 · MAL-test').waitFor();
    await button(security, 'Ricontrolla dipendenze').click();
    await security.getByText('Ricontrollo sul catalogo locale').waitFor();
    const moreResults = button(security, 'Mostra altri risultati');
    await moreResults.press('Enter');
    await moreResults.and(page.locator('[aria-disabled="true"]')).waitFor();  // all in sight: the button stays, with the focus
    assert.ok(await focused(moreResults));
    const searchReport = security.getByRole('searchbox', { name: 'Cerca nel rapporto' });
    await security.getByText('Componenti identificati', { exact: true }).waitFor();
    await searchReport.fill('10.1.1#2');
    await security.getByRole('button', { name: /fmt.*10.1.1#2/ }).click();
    await security.getByText(/cpp\/vcpkg.json.*Transitiva/).waitFor();
    await searchReport.fill('MAL-test-6');
    await security.getByRole('button', { name: /MAL-test-6/ }).click();
    await security.getByText(/web\/package-lock.json/).waitFor();
    await searchReport.fill('latest');
    await security.getByRole('button', { name: /latest/ }).click();
    await security.getByText(/Installata · 20.1.7/).waitFor();
    await button(security, 'Torna al risultato salvato').click();
    await security.getByText('Risultato salvato con l’analisi').waitFor();
    // A failed report write has a reason but no counts or alerts.
    const unavailable = { state: 'unavailable', reason: 'stale dependency evidence, refresh the snapshot first' };
    const steps = planDone.steps.map(s => s.id === 'check_dependencies' ? { ...s, outcome: 'none', security: unavailable } : s);
    await serve({ run: { pass: { state: 'fresh' }, plan: { ...planDone, steps } } });
    await security.getByText('Dipendenze non verificate').waitFor();
    await serve({});
    await security.getByText('Copertura parziale').waitFor();
    await forward('Apri il grafo').click();
    await screen('Grafo');
    await onContent();
    await tab('Analisi').click();
    // A narrow window holds both. Then what was kept of where the person looked goes: what follows starts as a first opening.
    await page.setViewportSize({ width: 390, height: 820 });
    await security.waitFor();
    await back.click();
    await synthesis.waitFor();
    assert.ok(await fits());
    await thing('Client').waitFor();
    assert.ok(await fits());
    await back.click();
    await stepPanel('Esecuzione').waitFor();
    await back.click();
    await entries.waitFor();
    await back.click();
    await run.waitFor();
    assert.ok(await fits());
    await page.setViewportSize({ width: 1280, height: 850 });
    await page.evaluate(() => localStorage.removeItem('daodan-app-v3'));
    await page.reload();
    await stage('Repository').waitFor();
  }
  // What waits for the person's answer: the drawer opens by itself and moves no focus, and closed it waits for something else.
  {
    const serve = patch => page.evaluate(state => window.setServerState(state), patch);
    const drawer = page.getByRole('complementary', { name: 'Richieste', exact: true });
    const bell = name => page.getByRole('toolbar', { name: 'Daodan', exact: true }).getByRole('button', { name });
    const button = (where, name) => where.getByRole('button', { name, exact: true });
    const card = tool => drawer.getByRole('article', { name: new RegExp(`^${tool} vuole accedere`) });
    const said = text => drawer.getByRole('list', { name: 'Notifiche', exact: true }).getByRole('listitem').filter({ hasText: text });
    const asks = (tool, host, more) => ({ tool, project: '/p', requests: [{ host, port: 443, address: '93.184.216.34', network: false, declared_in: [], ...more }] });
    const gradle = asks('gradle', 'repo.example.com', { declared_in: ['build.gradle'] }), npm = asks('npm', 'nexus.local', { address: '192.168.1.20', network: true });
    await stage('Moduli').click();
    await onTitle('Moduli');
    await serve({ egress: [gradle] });
    await drawer.waitFor();
    await onTitle('Moduli');  // the focus is where it was
    assert.match(await card('gradle').innerText(),
      /repo\.example\.com:443[\s\S]*93\.184\.216\.34[\s\S]*build\.gradle[\s\S]*Solo ora[\s\S]*Sempre[\s\S]*Consenti[\s\S]*Nega/);
    await bell(/1 richiesta aspetta la tua risposta/).and(page.locator('[aria-pressed="true"]')).waitFor();
    await button(drawer, 'Chiudi').click();
    await drawer.waitFor({ state: 'hidden' });
    await serve({ egress: [gradle], links: { state: 'running' } });  // the same: it stays closed
    await page.waitForTimeout(300);
    assert.equal(await drawer.isVisible(), false);
    await serve({ egress: [gradle, npm] });  // another: it opens
    await card('npm').getByText('Rete locale', { exact: true }).waitFor();
    await card('npm').getByText('È nella tua rete locale.').waitFor();
    mode.egress = [gradle];
    await button(card('npm'), 'Nega').click();
    await card('npm').waitFor({ state: 'detached' });
    await card('gradle').waitFor();
    assert.deepEqual(hostRequests, [{ hosts: ['nexus.local'], reply: 'no' }]);
    await said('Host rifiutati per questa analisi: nexus.local.').waitFor();
    // What is chosen takes its place, and the button brings it back; on the repository the wait is said too. Beside the drawer the tree
    // folds above the list.
    await main.getByRole('region', { name: 'Dipendenze', exact: true }).getByRole('button', { name: 'Moduli', exact: true }).click();
    await main.getByRole('treeitem', { name: 'web', exact: true }).click();
    await page.getByRole('complementary', { name: 'Modulo', exact: true }).waitFor();
    await bell(/1 richiesta/).click();
    await card('gradle').waitFor();
    await stage('Repository').click();  // it is not of a step
    await card('gradle').waitFor();
    await main.getByRole('region', { name: 'In attesa della tua risposta', exact: true }).getByText('repo.example.com:443', { exact: true }).waitFor();
    await page.keyboard.press('Escape');
    await drawer.waitFor({ state: 'hidden' });
    await button(main, 'Rispondi').click();
    await card('gradle').waitFor();
    // A command someone proposes waits there too. With nothing left the drawer says so, and the palette opens and closes it.
    await serve({ egress: [], commands: [{ kind: 'tests', root: '.', argv: ['pytest', '-q'], by: 'assistant', grade: 'proposto', author: 'ada', stated_at: '' }] });
    await drawer.getByText('Nessuna richiesta di rete.', { exact: true }).waitFor();
    await drawer.getByText('pytest -q', { exact: true }).waitFor();
    await drawer.getByRole('button', { name: /^Conferma il comando/ }).click();
    await drawer.getByText('Nessuna richiesta.', { exact: true }).waitFor();
    assert.equal(commandRequests.at(-1).action, 'confirm');
    await said('Comando confermato: Esecuzione dei test nella radice del progetto.').waitFor();
    assert.match(await said('Comando confermato').innerText(), /\d\d:\d\d/);
    await bell(/^Richieste\. \d+ notific(a|he) da leggere$/).waitFor();
    // Read once the drawer is closed; emptied, it says so.
    await choose('Richieste');
    await drawer.waitFor({ state: 'hidden' });
    await page.getByRole('button', { name: 'Richieste', exact: true }).click();
    await button(drawer, 'Svuota').click();
    await drawer.getByText('Nessuna notifica.', { exact: true }).waitFor();
    assert.equal(await drawer.getByRole('switch').count(), 0);  // a browser has no notices on the desktop
    await choose('Richieste');
    await drawer.waitFor({ state: 'hidden' });
    // On a phone it would cover the page: it is said, and the button says how many.
    await page.setViewportSize({ width: 390, height: 820 });
    await serve({ egress: [npm] });
    await page.getByRole('status', { name: 'Notifiche', exact: true }).getByText('1 richiesta aspetta la tua risposta.', { exact: true }).waitFor();
    assert.deepEqual([await drawer.count(), await page.getByRole('dialog', { name: 'Richieste' }).count(), await fits()], [0, 0, true]);
    await page.getByRole('button', { name: /^Richieste. 1 richiesta aspetta/ }).click();
    await page.getByRole('dialog', { name: 'Richieste' }).getByText('nexus.local:443', { exact: true }).waitFor();
    assert.ok(await fits());
    await page.setViewportSize({ width: 1280, height: 850 });
    await serve({});
    await page.evaluate(() => localStorage.removeItem('daodan-app-v3'));
    await page.reload();
    await stage('Repository').waitFor();
  }
  // A received file offers review in both places, without the checkout's editing or execution controls.
  {
    const file = { context: { ...run, run_id: 'file-shop', opened_file: 'shop.daodan' }, run: null };
    const command = { kind: 'tests', root: 'api', runner: 'pytest', argv: ['pytest', '-x'], by: 'user', grade: 'proposto', author: 'Ada', stated_at: '' };
    const drawer = page.getByRole('complementary', { name: 'Richieste', exact: true });
    const dialog = page.getByRole('dialog', { name: 'Comandi del progetto', exact: true });
    await page.evaluate(state => window.setServerState(state), { ...file, commands: [command] });
    await drawer.getByText('pytest -x', { exact: true }).waitFor();
    assert.equal(await drawer.getByRole('button', { name: /^Togli il comando/ }).count(), 0);
    await choose('Comandi del progetto');
    await dialog.getByText(/Impostato da Ada/).waitFor();
    await dialog.getByText(/servono i sorgenti/).waitFor();
    assert.equal(await dialog.getByRole('button', { name: /Imposta il comando|Togli il comando|Esegui/ }).count(), 0);
    await page.route('**/api/app/command*', async route => {
      commandRequests.push(route.request().postDataJSON());
      await route.fulfill({ json: { ...fresh, ...file, commands: [{ ...command, grade: 'confermato', author: 'me' }] } });
    }, { times: 1 });
    await dialog.getByRole('button', { name: /^Conferma il comando/ }).click();
    await dialog.getByText('Confermato da te', { exact: true }).waitFor();
    assert.deepEqual(commandRequests.at(-1), { action: 'confirm', run_id: 'file-shop', kind: 'tests', root: 'api', runner: 'pytest' });
    assert.equal(await dialog.getByRole('button', { name: /^Conferma il comando/ }).count(), 0);
    await page.evaluate(() => localStorage.removeItem('daodan-app-v3'));
    await page.reload();
    await stage('Repository').waitFor();
  }
  // The vault: its window opens with the page where it holds something, a wrong password stays on it with the focus, and a lost one makes an
  // empty vault only after the question. Put off, it leaves the page free for this run of the server, and the palette opens it again.
  {
    const vault = state => ({ state, cause: null, path: '/home/ada/.cache/daodan/secrets.daodan-vault', plain: false }), sent = [];
    const phone = await opened(browser, { width: 390 });
    await phone.addInitScript(stream, { ...fresh, vault: vault('locked') });
    await phone.route('**/api/app/vault*', route => {
      const body = route.request().postDataJSON();
      sent.push(body);
      return route.fulfill(body.password === 'sbagliata' ? { status: 400, json: { error: 'La password non apre la cassaforte.' } }
        : { json: { ...fresh, vault: vault(body.restart ? 'none' : 'open') } });
    });
    const dialog = name => phone.getByRole('dialog', { name, exact: true }), button = (where, name) => where.getByRole('button', { name, exact: true });
    const onField = async (where, name) => { const field = where.getByLabel(name, { exact: true }); await field.and(phone.locator(':focus')).waitFor(); return field; };
    const palette = async () => { await phone.keyboard.press('Control+k'); await phone.getByRole('option', { name: 'Cassaforte…' }).first().click(); };
    const shut = dialog('Apri la cassaforte'), made = dialog('Scegli la password della cassaforte'), sure = dialog('Ricominciare da una cassaforte vuota?');
    await phone.goto('http://daodan.test/app/?token=test');
    await (await onField(shut, 'Password')).press('Enter');
    await shut.getByText('Scrivi la password.', { exact: true }).waitFor();
    await (await onField(shut, 'Password')).fill('sbagliata');
    await phone.keyboard.press('Enter');
    await shut.getByText('La password non apre la cassaforte.', { exact: true }).waitFor();
    const typed = async field => [await field.getAttribute('type'), await field.getAttribute('autocomplete')];
    assert.deepEqual(await typed(await onField(shut, 'Password')), ['password', 'current-password']);  // the one password a browser may keep and fill in
    assert.ok(await phone.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await button(shut, 'Più tardi').click();
    await shut.waitFor({ state: 'hidden' });
    // Put off, it does not open by itself when the page is loaded again, as it is at each return from the map: the state is read, and
    // no window is there.
    await phone.reload();
    await phone.getByText('demo/shop', { exact: true }).first().waitFor();
    assert.equal(await shut.count(), 0);
    await palette();
    await button(shut, 'Password dimenticata').click();
    await button(sure, 'Annulla').click();
    await button(shut, 'Password dimenticata').click();
    await button(sure, 'Ricomincia da vuota').click();
    assert.deepEqual(await typed(await onField(made, 'Password')), ['password', 'new-password']);
    await (await onField(made, 'Password')).fill('breve');
    await button(made, 'Crea la cassaforte').click();
    await made.getByText('Servono almeno 8 caratteri.', { exact: true }).waitFor();
    await (await onField(made, 'Password')).fill('una password lunga');
    await made.getByLabel('Ripeti la password', { exact: true }).fill('una password lungo');
    await phone.keyboard.press('Enter');
    await made.getByText('Le due password non sono uguali.', { exact: true }).waitFor();
    await (await onField(made, 'Ripeti la password')).fill('una password lunga');
    await phone.keyboard.press('Enter');
    await made.waitFor({ state: 'hidden' });
    assert.deepEqual(sent, [{ password: 'sbagliata' }, { restart: true }, { password: 'una password lunga' }]);
    await palette();
    await dialog('La cassaforte è aperta').getByText('/home/ada/.cache/daodan/secrets.daodan-vault', { exact: true }).waitFor();
    await phone.context().close();
  }
  // The password of a `.daodan`: a file that has one waits for it, in a window that comes after the vault's. A copy of it keeps the password,
  // takes another written twice, or goes without.
  {
    const file = { ...fresh, context: { ...run, run_id: 'file-shop', opened_file: 'shop.daodan', protected: true }, run: null };
    const vault = { state: 'locked', cause: null, path: '/home/ada/.cache/daodan/secrets.daodan-vault', plain: false }, path = '/home/ada/shop.daodan', sent = [];
    const phone = await opened(browser, { width: 390 });
    await phone.addInitScript(stream, { ...fresh, vault, locked_file: 'shop.daodan' });
    const chosen = { ...file, locked_file: 'altro.daodan' };
    await phone.route('**/api/app/project/upload*', async route => {
      await phone.evaluate(state => window.setServerState(state), chosen);  // the App's stream says it before the answer does
      await phone.waitForTimeout(100);
      return route.fulfill({ json: { project: null, repository: null, state: chosen } });
    });
    await phone.route(/\/api\/app\/project\/(unlock|save)/, route => {
      const body = route.request().postDataJSON();
      sent.push(body);
      return route.fulfill(body.password === 'sbagliata' ? { status: 400, json: { error: 'La password non apre questo file.' } } : { json: body.path ? { path } : file });
    });
    const dialog = name => phone.getByRole('dialog', { name, exact: true });
    const onField = async (where, name) => { const field = where.getByLabel(name, { exact: true }); await field.and(phone.locator(':focus')).waitFor(); return field; };
    const shut = dialog('Apri la cassaforte'), locked = dialog('Il file è protetto da una password'), copy = dialog('Salva una copia del file di progetto');
    await phone.goto('http://daodan.test/app/?token=test');
    await onField(shut, 'Password');
    assert.equal(await locked.count(), 0);
    await shut.getByRole('button', { name: 'Più tardi', exact: true }).click();
    await locked.getByText(/^Per aprire shop.daodan serve la password/).waitFor();
    // Someone else chose it: a browser that keeps the vault's password must not fill it in here, where the right one would follow it.
    assert.equal(await (await onField(locked, 'Password')).getAttribute('autocomplete'), 'new-password');
    await (await onField(locked, 'Password')).fill('sbagliata');
    await phone.keyboard.press('Enter');
    await locked.getByText('La password non apre questo file.', { exact: true }).waitFor();
    await (await onField(locked, 'Password')).fill('quella giusta');
    await phone.keyboard.press('Enter');
    await locked.waitFor({ state: 'hidden' });
    const protect = copy.getByRole('switch', { name: 'Proteggi con una password', exact: true }), password = copy.getByLabel('Password', { exact: true });
    const copying = async () => {
      await phone.keyboard.press('Control+k');
      await phone.getByRole('option', { name: 'Salva una copia del file di progetto…' }).first().click();
      await (await onField(copy, 'Percorso del file')).fill(path);
      assert.deepEqual([await protect.isChecked(), await password.inputValue()], [true, '']);  // as the file shown is, and nothing typed before
    };
    await copying();
    await password.fill('un’altra password');
    await phone.keyboard.press('Enter');
    await copy.getByText('Le due password non sono uguali.', { exact: true }).waitFor();
    assert.ok(await phone.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await (await onField(copy, 'Ripeti la password')).fill('un’altra password');
    await phone.keyboard.press('Enter');
    await copy.waitFor({ state: 'hidden' });
    await copying();
    await phone.keyboard.press('Enter');
    await copy.waitFor({ state: 'hidden' });
    await copying();
    await protect.press('Space');
    await password.waitFor({ state: 'detached' });
    await copy.getByRole('button', { name: 'Salva la copia', exact: true }).click();
    await copy.waitFor({ state: 'hidden' });
    // Another file, chosen from the disk: its window takes the place of the one it was chosen in, and closed leaves what was open.
    await phone.keyboard.press('Control+k');
    await phone.getByRole('option', { name: 'Apri un file .daodan…' }).first().click();
    await dialog('Apri un file .daodan').locator('input[type="file"]').setInputFiles({ name: 'altro.daodan', mimeType: 'application/octet-stream', buffer: Buffer.from('chiuso') });
    await dialog('Apri un file .daodan').waitFor({ state: 'detached' });
    await onField(locked, 'Password');
    await locked.getByText(/^Per aprire altro.daodan serve la password/).waitFor();
    await phone.keyboard.press('Control+k');
    await phone.getByRole('option', { name: 'Apri un file .daodan…' }).first().click();
    await dialog('Apri un file .daodan').locator('button:focus').waitFor();
    assert.equal(await phone.getByRole('dialog').count(), 1);
    await phone.keyboard.press('Escape');
    await onField(locked, 'Password');  // no other file chosen: this one still waits
    await locked.getByRole('button', { name: 'Annulla', exact: true }).click();
    await locked.waitFor({ state: 'hidden' });
    await phone.locator('main:focus').waitFor();
    assert.deepEqual(sent, [{ password: 'sbagliata' }, { password: 'quella giusta' }, { path, protect: true, password: 'un’altra password' },
      { path, protect: true }, { path, protect: false }, { forget: true }]);
    // After Daodan started again, the file that waits holds the changes made since it was opened: the window says so, Escape and a
    // click outside leave it there, and the button that leaves names what goes with it.
    await phone.evaluate(state => window.setServerState(state), { ...file, locked_file: 'shop.daodan', locked_file_edited: true });
    await locked.getByText(/^Daodan è ripartito\. shop.daodan contiene le modifiche fatte da quando l’hai aperto/).waitFor();
    await onField(locked, 'Password');
    await phone.keyboard.press('Escape');
    await phone.mouse.click(4, 700);  // outside the window, on what dims the page
    // the click the window ignores leaves the focus on the page (Sigrid's Dialog does not take it back): the field is found by its label
    const refused = ['sba', 'gliata'].join('');
    await locked.getByLabel('Password', { exact: true }).fill(refused);
    await phone.keyboard.press('Enter');
    await locked.getByText('La password non apre questo file.', { exact: true }).waitFor();
    assert.deepEqual([sent.slice(6).map(Object.values), await locked.getByRole('button', { name: 'Annulla', exact: true }).count()], [[[refused]], 0]);
    await locked.getByRole('button', { name: 'Abbandona le modifiche', exact: true }).click();
    await locked.waitFor({ state: 'hidden' });
    assert.deepEqual(sent.slice(6).map(Object.entries), [[['password', refused]], [['forget', true]]]);
    await phone.context().close();
  }
  // The conversation of an exploration: what it asks waits in a card of its own, and a secret is typed in the field that hides it. What is
  // written meanwhile in the field of the chat would stay readable: it is not sent, and the person is told where the value goes.
  // A field that hides a value is never the one a browser fills with a saved password: it would put the vault's there. It takes one line:
  // several, pasted, would enter with a space for each line break, so they are left out, and the field says where such a value goes.
  // Secrets are given one after another by keyboard: the card that goes leaves the focus to the content and the next takes it from there,
  // while a question that finds the person writing elsewhere moves no focus.
  {
    const at = '2026-12-18T07:30:00+00:00', sent = [];
    const secret = (n, question) => ({ n, at, from: 'explorer', kind: 'ask', text: question, id: `t-${n}`, state: 'waiting', ask: { kind: 'secret', question } });
    const talk = { token: 't', next: 3, messages: [{ n: 1, at, from: 'explorer', kind: 'update', text: 'L’avvio di api si è fermato.' }, secret(2, 'Valore di SHOP_JWT_SECRET per api')] };
    const summary = () => ({ token: talk.token, next: talk.next, waiting: talk.messages.filter(one => one.state === 'waiting').map(one => one.id) });
    const tab = await opened(browser, { width: 1280 });
    await tab.addInitScript(stream, { ...fresh, dialogue: summary() });
    await tab.route('**/api/app/dialogue*', route => {
      if (route.request().method() !== 'POST') return route.fulfill({ json: { ...talk, asks: talk.messages.filter(one => one.id).map(({ id, state }) => ({ id, state })) } });
      const body = route.request().postDataJSON();
      sent.push(body);
      for (const one of talk.messages) if (one.id === body.ask) one.state = body.value === null ? 'declined' : 'answered';
      return route.fulfill({ json: { ...fresh, dialogue: summary() } });
    });
    await tab.goto('http://daodan.test/app/?token=test');
    await tab.getByRole('navigation', { name: 'Viste', exact: true }).getByRole('button', { name: /^Esplorazione/ }).click();
    const screen = tab.getByRole('main', { name: 'Esplorazione', exact: true });
    const card = screen.getByRole('region', { name: 'Dato riservato chiesto dall’esplorazione', exact: true });
    const message = screen.getByRole('textbox', { name: 'Messaggio', exact: true });
    const hidden = async field => [await field.getAttribute('type'), await field.getAttribute('autocomplete')];
    const value = card.getByLabel('Valore di SHOP_JWT_SECRET per api', { exact: true });
    assert.deepEqual(await hidden(value), ['password', 'new-password']);
    // A paste as the browser sends it to the page: whether the field took it is whether the page let it be.
    const pasted = (field, text) => field.evaluate((input, clip) => {
      const data = new DataTransfer();
      data.setData('text/plain', clip);
      return input.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
    }, text);
    const MANY = 'Un valore di più righe non entra in questo campo: se i manifest indicano un file, sceglilo fra i file dell’avvio.';
    assert.equal(await pasted(value, 'prima riga\nseconda riga\nterza riga\n'), false);
    await card.getByRole('alert').filter({ hasText: MANY }).waitFor();
    assert.equal(await pasted(value, 'una riga sola\n'), true);  // the break at the end of a copied line
    await card.getByRole('alert').waitFor({ state: 'detached' });
    assert.equal(await message.getAttribute('placeholder'), 'Scrivi all’esplorazione: un’indicazione');  // it asks for no value
    await message.fill('scritto nel campo sbagliato');
    await message.press('Enter');
    await tab.getByRole('status', { name: 'Notifiche', exact: true }).getByText('Scrivi il valore nel campo che lo nasconde: qui resterebbe leggibile.', { exact: true }).waitFor();
    assert.deepEqual([sent, await screen.getByText('scritto nel campo sbagliato', { exact: true }).count()], [[], 0]);
    const asks = async question => {  // the next request comes with the stream, some time after the answer
      talk.messages.push(secret(talk.next, question));
      talk.next += 1;
      await tab.evaluate(state => window.setServerState(state), { dialogue: summary() });
      return card.getByLabel(question, { exact: true });
    };
    const onContent = () => tab.waitForFunction(() => document.activeElement?.tagName === 'MAIN');
    await value.fill('un valore di prova');
    await value.press('Enter');
    await onContent();  // its card is gone, and the keys still work
    const access = await asks('Utente per entrare in api');
    await access.and(tab.locator(':focus')).waitFor();
    await access.fill('ada');
    await access.press('Enter');
    await onContent();
    assert.deepEqual(sent, [{ ask: 't-2', value: 'un valore di prova' }, { ask: 't-3', value: 'ada' }]);
    await message.fill('Prova la pagina dei report');
    const later = await asks('Valore di SHOP_REPORT_URL per api');
    await later.waitFor();
    assert.ok(await message.evaluate(field => field === document.activeElement));  // what they were writing keeps the focus
    // The values of a start, in the list of the commands: one written for a variable it has, and one for a variable added.
    await tab.getByRole('navigation', { name: 'Viste', exact: true }).getByRole('button', { name: /^Analisi/ }).click();
    await tab.getByRole('list', { name: 'Percorso di analisi', exact: true }).getByRole('button', { name: /^Esecuzione/ }).click();
    const web = tab.getByRole('region', { name: 'Comandi da eseguire', exact: true }).getByRole('region', { name: 'web', exact: true });
    await web.getByRole('button', { name: 'Aggiungi variabile: Avvio dell’app in web', exact: true }).click();
    const added = web.getByLabel('Valore nuova variabile: Avvio dell’app in web', { exact: true });
    assert.deepEqual(await hidden(added), ['password', 'new-password']);
    assert.equal(await pasted(added, 'a\nb'), false);
    await web.getByRole('alert').filter({ hasText: MANY }).waitFor();
    await web.getByRole('button', { name: 'Annulla', exact: true }).click();
    await web.getByRole('combobox', { name: 'Variabile DATABASE_URL: Avvio dell’app in web', exact: true }).click();
    await tab.getByRole('option', { name: 'Valore personalizzato…', exact: true }).click();
    const own = web.getByLabel('Valore personalizzato per DATABASE_URL', { exact: true });
    assert.deepEqual(await hidden(own), ['password', 'new-password']);
    assert.equal(await pasted(own, 'a\nb'), false);
    await web.getByRole('alert').filter({ hasText: MANY }).waitFor();
    await own.fill('postgres://localhost/shop');  // written by hand, the field has nothing more to say
    await web.getByRole('alert').waitFor({ state: 'detached' });
    await tab.context().close();
  }
  // ticket 22: the graph
  {
    const tab = name => page.getByRole('navigation', { name: 'Viste', exact: true }).getByRole('button', { name: new RegExp(`^${name}`) });
    const panel = main.getByRole('region', { name: 'Grafo del codice', exact: true });
    const canvas = panel.getByRole('group', { name: 'Grafo interattivo', exact: true });
    const thing = name => canvas.getByRole('button', { name: new RegExp(`^${name},`) });
    const button = (where, name) => where.getByRole('button', { name, exact: true });
    const says = (where, text) => where.getByText(text, { exact: true }).waitFor();
    const detail = name => page.getByRole('complementary', { name, exact: true });
    const group = detail('Dettaglio del gruppo'), groupIs = name => group.getByRole('heading', { name, exact: true }).waitFor();
    const marked = name => thing(name).and(page.locator('[aria-current="true"]')).waitFor();
    const focusOn = start => page.waitForFunction(text => document.activeElement?.getAttribute('aria-label')?.startsWith(text), start);
    const onCanvas = () => page.waitForFunction(() => document.activeElement?.closest('[aria-roledescription="grafo"]'));
    const serve = patch => page.evaluate(state => window.setServerState(state), patch);
    const search = panel.getByRole('searchbox', { name: 'Cerca un gruppo o un file', exact: true });
    // The perimeter of the graph and the face of its nodes are behind one button: its card is opened, used and closed.
    const scopeButton = panel.getByRole('button', { name: /^(Perimetro e vista|Vista)\b/ });
    const filter = name => page.getByRole('combobox', { name, exact: true });
    const view = name => page.getByRole('button', { name, exact: true });
    const inScope = async act => {
      await scopeButton.click();
      await filter('Direzione').waitFor();
      const found = await act();
      await scopeButton.click();
      await filter('Direzione').waitFor({ state: 'detached' });
      return found;
    };
    const pick = (name, option) => inScope(async () => {
      await filter(name).click();
      await page.getByRole('option', { name: option, exact: true }).click();
    });
    const clear = button(panel, 'Azzera filtri').first();  // over the canvas: where nothing is found there is another one
    // A graph that cannot be read says why, with Riprova; its filters wait in their place.
    mode.graphStatus = 500;
    await tab('Grafo').click();
    const unread = panel.getByRole('alert').filter({ hasText: 'Grafo non disponibile.' });
    assert.match(await unread.innerText(), /Errore[\s\S]*grafo non letto[\s\S]*Riprova/);
    for (const control of [button(panel, 'Nature'), button(panel, 'Evidenzia'), button(panel, 'Nascondi'), scopeButton, search, clear]) assert.ok(await control.isDisabled());
    await page.keyboard.press('Control+f');
    await page.getByText('Questa vista non ha una ricerca.').last().waitFor();
    mode.graphStatus = 200;
    await button(unread, 'Riprova').click();
    await button(canvas, 'Client, 1 file · confermato').waitFor();
    await button(canvas, 'Server, 6 file · confermato').waitFor();
    assert.ok(await inMain());
    // It opens alone, as tall as the panel leaves; a thing pressed has its details.
    assert.equal(await group.isVisible(), false);
    await panel.getByText(/^Codice · 2 \/ 2 nodi/).waitFor();
    assert.ok((await canvas.boundingBox()).height >= 560);
    await thing('Server').click();
    await groupIs('Server');
    await marked('Server');
    assert.equal(await canvas.getAttribute('aria-roledescription'), 'grafo');
    assert.equal(await page.getByRole('link', { name: 'Apri l’esploratore', exact: true }).getAttribute('href'), '/?token=test&run=demo');
    // The lines are said by their words, to screen readers always, and by their key, with how many are in view.
    const heard = await thing('Client').evaluate(el => el.getAttribute('aria-describedby').split(' ').map(id => document.getElementById(id)?.textContent).join(' '));
    for (const text of ['1 chiamata · osservata in esecuzione, verso Server', '1 chiamata · incerta', 'destinazioni in conflitto', 'Alt e una freccia lo spostano']) {
      assert.ok(heard.includes(text), text);
    }
    const lineKinds = page.getByRole('list', { name: 'Tipi di nodo e di linea', exact: true });  // in the foot
    assert.match(await lineKinds.innerText(),
      /Relazioni\s*1[\s\S]*Osservata in esecuzione\s*1[\s\S]*Prova insufficiente\s*2/);
    await says(panel, '4 relazioni nel grafo');
    // The filters: the kind of relation, the neighbourhood of the group it is read from, the search. One button clears them.
    assert.ok(await clear.isDisabled());
    await pick('Relazioni', 'Import');
    await says(panel, '0 relazioni nel grafo');
    await lineKinds.waitFor({ state: 'detached' });
    await clear.click();
    await says(panel, '4 relazioni nel grafo');
    await page.getByText('Filtri azzerati: tutti i gruppi del grafo sono visibili.', { exact: true }).waitFor();
    assert.deepEqual([await focused(search), await clear.isDisabled()], [true, true]);
    await pick('Profondità', '1 livello');
    await pick('Direzione', 'Dipendenze →');  // nothing leaves the server
    await panel.getByText(/^Codice · 1 \/ 2 nodi/).waitFor();
    await thing('Client').waitFor({ state: 'detached' });
    await clear.click();
    await panel.getByText(/^Codice · 2 \/ 2 nodi/).waitFor();
    await tab('Grafo').focus();
    await page.keyboard.press('Control+f');
    assert.ok(await focused(search));
    await search.fill('server/file5');
    await thing('Client').waitFor({ state: 'detached' });
    await thing('Server').waitFor();
    await search.fill('niente');
    await says(panel, 'Nessun gruppo trovato');
    await button(panel, 'Azzera filtri').last().click();
    await thing('Client').waitFor();
    assert.deepEqual([await focused(search), await search.inputValue()], [true, '']);
    // Nature filter in the App: highlight dims non-matching nodes, absent nature shows a Note, hide empties the view and persists in daodan-app-v3.
    await button(panel, 'Nature').click();
    await page.getByRole('menuitemcheckbox', { name: 'Dati', exact: true }).click();
    await page.keyboard.press('Escape');
    await panel.getByText('Nessun nodo di natura dati').waitFor();
    await thing('Client').and(page.locator('[data-dimmed]')).waitFor();
    // Server is still selected, so it stays bright until its inspector closes; closing it dims Server too.
    assert.equal(await thing('Server').evaluate(el => el.hasAttribute('data-dimmed')), false);
    await group.getByRole('button', { name: 'Chiudi', exact: true }).click();
    await group.waitFor({ state: 'hidden' });
    await thing('Server').and(page.locator('[data-dimmed]')).waitFor();
    await button(panel, 'Nascondi').click();
    await says(panel, 'Nessun gruppo trovato');
    await panel.getByText('Nessun nodo di natura dati').waitFor();
    assert.deepEqual(
      await page.evaluate(() => { const k = JSON.parse(localStorage.getItem('daodan-app-v3')); return [k.natures, k.natureMode]; }),
      [['dati'], 'hide'],
    );
    await clear.click();
    await button(panel, 'Evidenzia').click();
    await thing('Client').waitFor();
    await thing('Server').waitFor();
    assert.equal(await canvas.locator('[data-dimmed]').count(), 0);
    await tab('Grafo').focus();
    await page.keyboard.press('F6');
    assert.ok(await inMain());
    // A logo that does not come leaves the icon of the kind, in its place.
    await thing('Client').locator('img').waitFor({ state: 'detached' });
    assert.equal(await thing('Client').locator('svg').count(), 1);
    assert.ok(markRequests.includes('?id=react&token=test'));
    // A group chosen: what it is, its stack, its relations with what proves them, and its files, each with what is recorded in it.
    await thing('Client').click();
    await groupIs('Client');
    await marked('Client');
    assert.match(await group.innerText(), /Cartella selezionata\s*confermato[\s\S]*Responsabilità non descritta nel grafo\.[\s\S]*File assegnati\s*1\s*Relazioni nel grafo\s*4\s*Provenienza\s*Cartella del checkout/);
    assert.match(await group.getByRole('list', { name: 'Tecnologie', exact: true }).innerText(), /React\s*framework\s*package\.json:12/);
    for (const text of ['Altre dipendenze dichiarate: 3', 'Nessuna evidenza dichiarata.']) await says(group, text);
    await button(group, 'Relazioni del gruppo (4)').click();
    const relations = group.getByRole('list', { name: 'Relazioni del gruppo (4)', exact: true }).getByRole('listitem');
    await relations.first().waitFor();
    assert.equal(await relations.count(), 4);
    assert.match(await relations.first().innerText(), /→ Server\s*1 chiamata/);
    await button(group, 'Prove delle chiamate (2)').click();
    const proofs = group.getByRole('list', { name: 'Prove delle chiamate (2)', exact: true });
    for (const text of ['Client → Server · osservata in esecuzione',
      'Client → Server · osservata in esecuzione · destinazioni in conflitto']) await says(proofs, text);
    await button(group, 'Client/file0.ts').click();
    await says(group, 'chiama · save · osservata in esecuzione · riga 3 · Server/file1.ts');
    assert.ok(await selectable(proofs.getByText('Client → Server · osservata in esecuzione', { exact: true })));
    // By keyboard the arrows follow the lines and Enter chooses; the details follow the choice, with every file in place.
    await thing('Client').focus();
    await page.keyboard.press('ArrowRight');
    await focusOn('Server,');
    await page.keyboard.press('Enter');
    await groupIs('Server');
    await button(group, 'Tutti i 6 file').click();
    const files = group.getByRole('list', { name: 'Tutti i 6 file', exact: true }).getByRole('listitem');
    await files.first().waitFor();
    assert.equal(await files.count(), 6);
    assert.equal(await group.getByRole('list', { name: 'Tecnologie', exact: true }).count(), 0);
    await thing('Client').click();
    await groupIs('Client');
    assert.equal(await button(group, 'Tutti i 6 file').count(), 0);
    await button(group, 'Chiudi').click();
    await group.waitFor({ state: 'hidden' });
    await canvas.locator('[aria-current]').waitFor({ state: 'detached' });
    await button(panel, 'Provenienza').click();
    const provenance = detail('Provenienza del grafo');
    await provenance.waitFor();
    await page.keyboard.press('Escape');
    await provenance.waitFor({ state: 'hidden' });
    // A group opens in place: a frame around what it holds, with the rest in sight, and its details; its button closes it. The focus
    // stays on it.
    const frame = canvas.getByRole('group', { name: 'Client, aperto, contiene un elemento', exact: true });
    await button(canvas, 'Apri Client').click();
    await frame.waitFor();
    await thing('main.ts').waitFor();
    await thing('Server').waitFor();
    await groupIs('Client');
    assert.match(await group.innerText(), /aperto sul posto[\s\S]*Elementi dentro\s*1\s*Relazioni nel grafo\s*4/);
    await onCanvas();
    await button(canvas, 'Chiudi Client').click();
    await frame.waitFor({ state: 'detached' });
    await button(canvas, 'Apri Client').waitFor();
    assert.equal(await thing('main.ts').count(), 0);
    await groupIs('Client');
    await onCanvas();
    // From the details too: one button opens and closes it, and keeps the focus.
    await button(group, 'Apri sul posto').click();
    await frame.waitFor();
    await button(group, 'Chiudi il gruppo').and(page.locator(':focus')).waitFor();
    await button(canvas, 'Client').click();  // the title of the frame
    await groupIs('Client');
    // A file: its symbols are read; those that cannot be read say why, and are asked again.
    const symbolsRoute = url => url.pathname === '/api/app/symbols';
    await context.route(symbolsRoute, route => route.fulfill({ status: 500, json: { error: 'simboli non letti' } }));
    await thing('main.ts').click();
    await groupIs('main.ts');
    const symbols = group.getByRole('region', { name: 'Simboli e chiamate', exact: true });
    const noSymbols = symbols.getByRole('alert').filter({ hasText: 'Simboli non disponibili.' });
    await noSymbols.filter({ hasText: 'simboli non letti' }).waitFor();
    await context.unroute(symbolsRoute);
    await button(noSymbols, 'Riprova').click();
    await says(symbols, 'save');
    assert.match(await symbols.innerText(), /save\s*righe 1–5[\s\S]*Nessuna chiamata risolta da o verso i suoi simboli\./);
    assert.ok(await focused(symbols));
    // What was open is kept, and the graph is there alone. A logo that comes takes the place of the icon.
    mode.marks = true;
    await page.reload();
    await frame.waitFor();
    assert.equal(await group.isVisible(), false);
    await button(canvas, 'Chiudi Client').click();
    await frame.waitFor({ state: 'detached' });
    await thing('Client').waitFor();
    await thing('Client').locator('svg').waitFor({ state: 'detached' });
    assert.ok(await thing('Client').locator('img').evaluate(img => img.naturalWidth > 0));
    mode.marks = false;
    // Large group blocks (T2.D.8): a 432-file group opens as 300 files + «altri 132», opening the block loads all 432,
    // and closing the parent group drops its block id from graphOpen with no refusal notice.
    mode.bigGroup = true;
    const beforeBigApp = graphRequests.length;
    await button(canvas, 'Apri Server').click();
    await panel.getByText(/^Codice · 302 \/ 302 nodi/).waitFor();
    await canvas.getByRole('button', { name: 'altri 132, contiene 132 elementi, 132 file · confermato', exact: true }).waitFor();
    await button(canvas, 'Apri altri 132').click();
    await panel.getByText(/^Codice · 433 \/ 433 nodi/).waitFor();
    await button(canvas, 'Apri altri 132').waitFor({ state: 'detached' });
    mode.bigGroup = false;
    await button(canvas, 'Chiudi Server').click();
    await panel.getByText(/^Codice · 2 \/ 2 nodi/).waitFor();
    await thing('Server').waitFor();
    assert.equal(await page.getByText(/non si può più aprire/).count(), 0);
    assert.deepEqual(await page.evaluate(() => JSON.parse(localStorage.getItem('daodan-app-v3')).graphOpen), []);
    assert.deepEqual(graphRequests.slice(beforeBigApp).map(r => r.open), [['Server'], ['Server', 'more:Server#1'], []]);
    // Flows in the App (T2.D.9): step list beside the graph, parallel-edge selection in both directions, proof, closed-group boundaries and to_prove.
    mode.appFlows = true;
    await page.reload();
    await thing('Client').waitFor();
    const appFlows = panel.getByRole('list', { name: 'Flussi', exact: true });
    await appFlows.getByRole('button', { name: /^Pagamento\b/ }).click();
    const appFlow = detail('Flusso');
    await appFlow.getByRole('heading', { name: 'Pagamento', exact: true }).waitFor();
    await thing('Client, passi 1 e 2').waitFor();
    await thing('Server, passi 1, 2 e 3').waitFor();
    await page.getByRole('contentinfo').getByText(/Flusso seguito\s*2/).waitFor();
    const appSteps = appFlow.getByRole('list', { name: 'Passi del flusso', exact: true }).getByRole('listitem');
    assert.equal(await appSteps.count(), 3);
    const appEdgeConfirmed = canvas.getByRole('button', { name: 'Client verso Server, 1 chiamata, In corso', exact: true });
    const appEdgeObserved = canvas.getByRole('button', { name: 'Client verso Server, 1 chiamata · osservata in esecuzione, In corso', exact: true });
    const appStep1 = appSteps.nth(0).getByRole('button', { name: /^1\. Client chiama Server/ });
    const appStep2 = appSteps.nth(1).getByRole('button', { name: /^2\. Client chiama Server/ });
    await appStep1.click();
    await appEdgeConfirmed.and(page.locator('[aria-current="true"]')).waitFor({ state: 'attached' });
    assert.deepEqual([await appEdgeObserved.getAttribute('aria-current'), await appStep1.getAttribute('aria-current')], [null, 'true']);
    await appStep2.click();
    await appEdgeObserved.and(page.locator('[aria-current="true"]')).waitFor({ state: 'attached' });
    assert.deepEqual([await appEdgeConfirmed.getAttribute('aria-current'), await appStep2.getAttribute('aria-current')], [null, 'true']);
    assert.match(await appSteps.nth(1).innerText(), /se CARD_ENABLED/);
    await appFlow.getByRole('button', { name: 'Prova del passo 2', exact: true }).click();
    await appFlow.getByRole('region', { name: 'Prova del passo 2', exact: true }).getByText('Client/file0.ts:3', { exact: true }).waitFor();
    await appEdgeConfirmed.evaluate(el => el.focus());
    await page.keyboard.press('Enter');
    await appStep1.and(page.locator('[aria-current="true"]')).waitFor();
    assert.ok(await appFlow.isVisible());
    assert.equal(await appStep2.getAttribute('aria-current'), null);
    assert.match(await appFlow.getByRole('list', { name: 'Confini dei gruppi chiusi', exact: true }).innerText(), /entra in Pagamenti da a\.py · charge \(passo 1\)[\s\S]*esce da Pagamenti da b\.py · record \(passo 3\)/);
    await appFlow.getByText(/da dimostrare: nessun arco dentro Pagamenti lega a\.py · charge a b\.py · record/).waitFor();
    await appFlows.getByRole('button', { name: 'Tutto il grafo', exact: true }).click();
    await appFlow.waitFor({ state: 'hidden' });
    await button(canvas, 'Client verso Server, 1 chiamata').waitFor({ state: 'attached' });
    await button(canvas, 'Client verso Server, 1 chiamata · osservata in esecuzione').waitFor({ state: 'attached' });
    mode.appFlows = false;
    await page.reload();
    await thing('Client').waitFor();
    // Compact view in the App (T2.D.10): smaller boxes without second line, logo/icon kept, saved across reload.
    await inScope(() => view('Compatta').click());
    await canvas.and(page.locator('[data-compact]')).waitFor();
    await button(canvas, 'Client').waitFor();
    assert.equal(await canvas.getByText('1 file · confermato', { exact: true }).count(), 0);
    assert.equal(await inScope(() => view('Compatta').getAttribute('aria-pressed')), 'true');
    await page.reload();
    await canvas.and(page.locator('[data-compact]')).waitFor();
    await button(canvas, 'Client').waitFor();
    assert.equal(await inScope(() => view('Compatta').getAttribute('aria-pressed')), 'true');
    await inScope(() => view('Estesa').click());
    await canvas.and(page.locator(':not([data-compact])')).waitFor();
    await thing('Client').waitFor();
    // The overview: the run at a glance, and each figure a way into the graph or the code.
    await tab('Panoramica').click();
    const overview = page.getByRole('main', { name: 'Panoramica', exact: true });
    await overview.getByText('File analizzati', { exact: true }).waitFor();
    await button(overview, 'Grafo del piano').click();
    const planCanvas = page.getByRole('group', { name: 'Grafo del piano di analisi', exact: true });
    const findAction = planCanvas.getByRole('searchbox');
    await findAction.fill('Chiamate: go');
    await findAction.press('Enter');
    await detail('Azione').getByText('scip-go · 3 file', { exact: true }).waitFor();
    // A step with several items is a frame that holds them, and an item says what it reads, through its frame too.
    await planCanvas.getByRole('group', { name: /^Moduli, .*contiene 2 elementi$/ }).waitFor();
    await findAction.fill('Test: python');
    await findAction.press('Enter');
    await detail('Azione').getByText('Chiamate: python · Moduli', { exact: true }).waitFor();
    await page.keyboard.press('Escape');
    // The same plan on one time scale: a step with its time, and the way back to the graph.
    await button(page, 'Tempi').click();
    await page.getByRole('tree', { name: 'Analisi', exact: true }).getByRole('treeitem', { name: /^Chiamate, / }).waitFor();
    await page.getByText(/^Elenco dei file e Lettura del codice: /).waitFor();
    await button(page.getByRole('region', { name: 'Passo attivo', exact: true }), 'Grafo').click();  // «Grafo» is also a view of the app
    await planCanvas.waitFor();
    await button(page, 'Torna al passo').click();
    await button(page, 'Grafo del piano').waitFor();
    await tab('Panoramica').click();
    await button(overview, 'Grafo del codice').click();
    await thing('Client').waitFor();
    await tab('Panoramica').click();
    await overview.getByRole('button', { name: '3 informazioni mancanti' }).click();
    await detail('Che cosa manca').getByText(/go: no observer/).waitFor();
    await detail('Che cosa manca').getByText(/Copertura parziale/).waitFor();
    await page.keyboard.press('Escape');
    for (const card of ['Snodi', 'Dove sta il codice', 'Tecnologie']) await overview.getByText(card, { exact: true }).waitFor();
    // On a phone the project is named once, by the row of the state, and the figures stand in two columns.
    const named = overview.getByText('demo/shop', { exact: true }).filter({ visible: true });  // the screens left behind stay mounted, unseen
    assert.equal(await named.count(), 1);
    await page.setViewportSize({ width: 390, height: 820 });
    const figures = overview.getByRole('group', { name: 'Cifre del run', exact: true });
    await figures.waitFor();
    assert.equal(await named.count(), 0);
    const [first, second] = await Promise.all(['File analizzati', 'Relazioni'].map(name => figures.getByText(name, { exact: true }).boundingBox()));
    assert.ok(second.x > first.x && Math.abs(second.y - first.y) < 1, JSON.stringify([first, second]));
    await page.setViewportSize({ width: 1280, height: 850 });
    await figures.waitFor({ state: 'detached' });
    await overview.getByRole('button', { name: /^Client/ }).click();
    await groupIs('Client');
    await clear.click();
    // A flow chosen on the overview opens on the graph with its details, so its way into the code is in reach.
    mode.appFlows = true;
    await tab('Panoramica').click();
    await page.reload();
    await overview.getByRole('list', { name: 'Flussi', exact: true }).getByRole('button', { name: /^Pagamento/ }).click();
    await appFlow.getByRole('heading', { name: 'Pagamento', exact: true }).waitFor();
    // Its steps are written in files this run did not read: the way into the code is not offered, and why is said.
    const follow = appFlow.getByRole('button', { name: 'Segui nel codice', exact: true });
    await follow.waitFor();
    await page.waitForFunction(() => [...document.querySelectorAll('button')].some(b => b.textContent === 'Segui nel codice' && b.getAttribute('aria-disabled') === 'true' || b.textContent === 'Segui nel codice' && b.disabled));
    await appFlows.getByRole('button', { name: 'Tutto il grafo', exact: true }).click();
    await appFlow.waitFor({ state: 'hidden' });
    mode.appFlows = false;
    await page.reload();
    await thing('Client').waitFor();
    // The code: the files as a tree, the text of the one chosen, and its outline, each symbol a way to its line.
    await tab('Codice').click();
    const screen = name => page.getByRole('main', { name, exact: true }).waitFor();
    const code = page.getByRole('main');  // one screen, whose name is that of the place: the files, the changes, the problems
    await screen('Codice');
    await code.getByText('Scegli un file', { exact: true }).waitFor();
    await code.getByRole('searchbox', { name: 'Cerca un file', exact: true }).fill('main');
    await code.getByRole('treeitem', { name: /main\.ts/ }).click();
    await code.getByText(/export function charge/).first().waitFor();
    assert.deepEqual(sourceRequests, ['src/main.ts']);
    await button(code, 'Struttura').click();
    await detail('Struttura').getByRole('button', { name: /^refund/ }).click();
    await code.getByText('src/main.ts:8', { exact: true }).waitFor();
    assert.deepEqual(sourceRequests, ['src/main.ts']);  // another line of the same file asks nothing
    // What changed since another commit: a file at a time, ticked as it is read, and the other commit chosen. 
    await tab('Modifiche').click();
    await screen('Modifiche');
    const changed = code.getByRole('list', { name: 'File modificati', exact: true });
    await changed.getByRole('button', { name: /^main\.ts/ }).waitFor();
    await code.getByText('000000000000 → 111111111111', { exact: true }).waitFor();
    await code.getByText('await store.save(order);').waitFor();
    await code.getByRole('checkbox').press(' ');
    await code.getByText('5 file modificati · 1 letti', { exact: true }).waitFor();
    await changed.getByRole('button', { name: /^package-lock/ }).click();
    await code.getByText('La modifica è troppo lunga per essere mostrata qui.').waitFor();
    mode.changesCause = 'Git refused the comparison: no route to host';
    await code.getByRole('combobox', { name: 'Confronta con' }).click();
    await page.getByRole('option', { name: /^Analizzato/ }).click();
    await code.getByText(/no route to host/).waitFor();
    mode.changesCause = null;
    await button(code, 'Riprova').click();
    await changed.getByRole('button', { name: /^util\.ts/ }).click();
    await button(code, 'Leggi il file intero').click();
    await code.getByRole('treeitem', { name: /util\.ts/ }).waitFor();
    // The problems of the review and of the dependencies, the worst first: each opens its file at its line and says what is known of it.
    mode.findings = REVIEW;
    await tab('Problemi').click();
    await screen('Problemi');
    await code.getByRole('list', { name: 'Critici', exact: true }).getByRole('button', { name: /^Il pagamento si ripete/ }).click();
    await code.getByText('src/main.ts:3', { exact: true }).first().waitFor();
    await detail('Problema').getByText('Passa l’id dell’ordine come chiave di idempotenza.').waitFor();
    await code.getByRole('button', { name: /^lib-ciao 20\.1\.7: pacchetto malevolo.*20 avvisi/ }).waitFor();
    await code.getByText('1 parte non controllata').waitFor();
    await page.keyboard.press('Escape');
    // Left and come back to, the screen is as it was.
    await tab('Panoramica').click();
    await overview.getByRole('button', { name: /^3 problemi dalla review.*1 critico, 1 medio, 1 lieve/ }).waitFor();
    await tab('Problemi').click();
    await code.getByRole('list', { name: 'Critici', exact: true }).waitFor();
    await tab('Codice').click();
    await code.getByRole('treeitem', { name: /main\.ts/ }).waitFor();
    mode.findings = { findings: [], gaps: [] };
    await tab('Grafo').click();
    await thing('Client').waitFor();
    // Renamed node shows original analysis name in details and «Modifiche a mano», matches both names in search, and restores it via release (T2.D.13).
    mode.renamedNode = { manual: 'Pagamenti', original: 'MotoreOrdini', released: false };
    releaseRequests.length = 0;
    await page.reload();
    await thing('Pagamenti').waitFor();
    await search.fill('Pagamenti');
    await thing('Client').waitFor({ state: 'detached' });
    await thing('Pagamenti').waitFor();
    await search.fill('MotoreOrdini');
    await thing('Client').waitFor({ state: 'detached' });
    await thing('Pagamenti').waitFor();
    await clear.click();
    await thing('Client').waitFor();
    await thing('Pagamenti').click();
    await group.getByRole('heading', { name: 'Pagamenti', exact: true }).waitFor();
    assert.match(await group.getByRole('region', { name: 'Perimetro', exact: true }).innerText(), /Nome dell’analisi[\s\S]*MotoreOrdini/);
    assert.match(await group.getByRole('region', { name: 'Modifiche a mano', exact: true }).innerText(), /Nome dell’analisi[\s\S]*MotoreOrdini/);
    const nodeHistory = group.getByRole('list', { name: 'Cronologia del nodo', exact: true });
    await nodeHistory.getByText('R1 · Analisi · daodan', { exact: true }).waitFor();
    assert.match(await nodeHistory.innerText(), /R2 · Modifica a mano · ada[\s\S]*R1 · Analisi · daodan/);
    const restoreName = group.getByRole('button', { name: 'Torna al nome dell’analisi', exact: true });
    await restoreName.waitFor();
    await restoreName.click();
    await restoreName.waitFor({ state: 'detached' });
    await group.getByRole('heading', { name: 'MotoreOrdini', exact: true }).waitFor();
    await thing('MotoreOrdini').waitFor();
    assert.deepEqual(releaseRequests, [{ ref: 'Server', field: 'name', base_rev: 2 }]);
    assert.doesNotMatch(await group.getByRole('region', { name: 'Perimetro', exact: true }).innerText(), /Nome dell’analisi/);
    mode.renamedNode = null;
    // Profile selector and flow divergences in the App (T2.F.5).
    mode.appFlows = true;
    mode.profiles = true;
    await page.reload();
    await thing('Client').waitFor();
    await filter('Profilo').waitFor();
    assert.match(await filter('Profilo').innerText(), /Tutti i profili/);
    const appFlowsDiv = panel.getByRole('list', { name: 'Flussi', exact: true });
    const payWithDiv = appFlowsDiv.getByRole('listitem').filter({ hasText: '1 divergenza' }).getByRole('button', { name: /^Pagamento\b/ });
    await payWithDiv.click();
    const appFlowDiv = detail('Flusso');
    const appDivList = appFlowDiv.getByRole('list', { name: 'Divergenze tra profili', exact: true });
    await appDivList.waitFor();
    await appDivList.getByRole('button', { name: /^Client · 2 rami/ }).click();
    const appDivDetail = appFlowDiv.getByRole('region', { name: 'Divergenza: Client', exact: true });
    await appDivDetail.waitFor();
    const appDivText = await appDivDetail.innerText();
    assert.match(appDivText, /kubernetes-manifests[\s\S]*kubernetes-manifests\/config\.yaml:28[\s\S]*dichiarata/);
    assert.match(appDivText, /ledgermonolith[\s\S]*src\/ledgermonolith\/config\.yaml:31[\s\S]*dichiarata/);
    await appDivDetail.getByRole('button', { name: 'Mostra profilo kubernetes-manifests', exact: true }).click();
    await filter('Profilo').filter({ hasText: 'kubernetes-manifests' }).waitFor();
    await appDivDetail.getByRole('button', { name: 'Tutti i profili', exact: true }).click();
    await filter('Profilo').filter({ hasText: 'Tutti i profili' }).waitFor();
    mode.profiles = false;
    mode.appFlows = false;
    await page.reload();
    await thing('Server').waitFor();
    // The things move, by the keys too, and one button puts them back.
    await thing('Server').focus();
    await page.keyboard.press('Alt+ArrowDown');
    await button(canvas, 'Riordina').click();
    await button(canvas, 'Riordina').waitFor({ state: 'detached' });
    // Another screen takes the details away; on a narrow window they cover the end of the graph.
    await tab('Analisi').click();
    await group.waitFor({ state: 'hidden' });
    await tab('Grafo').click();
    await thing('Client').waitFor();
    assert.equal(await group.isVisible(), false);
    // The relations in view as a list, with the same filters.
    await button(panel, 'Elenco delle relazioni').click();
    const relationTable = panel.getByRole('table', { name: 'Relazioni', exact: true });
    const relationRows = relationTable.locator('tbody').getByRole('row');
    await relationRows.nth(3).waitFor();
    await relationRows.nth(1).click();
    await button(detail('Relazione'), 'Mostra nel grafo').click();
    await canvas.waitFor();
    await detail('Relazione').getByRole('heading', { name: 'Client → Server' }).waitFor();
    await button(panel, 'Elenco delle relazioni').click();
    await relationRows.nth(1).and(page.locator('[aria-current=true]')).waitFor();
    await pick('Relazioni', 'Import');
    await detail('Relazione').waitFor({ state: 'hidden' });
    await panel.getByText('Nessuna relazione', { exact: true }).waitFor();
    await clear.click();
    await button(panel, 'Elenco delle relazioni').click();
    await thing('Client').waitFor();
    // The graph alone in the window; Escape closes the details first, then gives the rest back.
    const whole = button(panel, 'Grafo a tutta finestra');
    await whole.click();
    await page.getByText('Contesto pronto', { exact: true }).waitFor({ state: 'detached' });
    await thing('Client').click();
    await group.waitFor();
    await page.keyboard.press('Escape');
    await group.waitFor({ state: 'hidden' });
    await whole.and(page.locator('[aria-pressed="true"]')).waitFor();
    await page.keyboard.press('Escape');
    await page.getByText('Contesto pronto', { exact: true }).waitFor();
    await thing('Client').click();
    await group.waitFor();
    await page.setViewportSize({ width: 900, height: 820 });
    const sheet = page.getByRole('dialog', { name: 'Dettaglio del gruppo' });
    await sheet.waitFor();
    await button(sheet, 'Chiudi').click();
    await sheet.waitFor({ state: 'detached' });
    await thing('Client').waitFor();
    assert.ok(await fits());
    await page.setViewportSize({ width: 390, height: 820 });
    await thing('Client').waitFor();
    assert.deepEqual([(await canvas.boundingBox()).height >= 200, await fits()], [true, true]);
    await page.setViewportSize({ width: 1280, height: 850 });
    // Without a repository there is no graph. Then what was kept of where the person looked goes: what follows starts as a first opening.
    await serve({ context: null, job: { state: 'idle' } });
    await says(panel, 'Nessun grafo');
    await button(panel, 'Vai al repository').click();
    await stepPanel('Repository').waitFor();
    await onContent();
    await page.evaluate(() => localStorage.removeItem('daodan-app-v3'));
    await page.reload();
    await stepPanel('Repository').waitFor();
  }
  // ticket 23: the engine and the questions
  {
    const serve = patch => page.evaluate(state => window.setServerState(state), patch);
    const wrong = text => main.getByRole('alert').filter({ hasText: text });
    const said = text => main.getByRole('status').filter({ hasText: text });  // what came of the form, when nothing is wrong
    const button = name => main.getByRole('button', { name, exact: true });
    const field = label => main.getByLabel(label, { exact: true });
    const focusOn = text => page.waitForFunction(wanted => document.activeElement?.textContent.trim() === wanted, text);
    const answered = async (path, reply) => {  // what a route answers, until it is left to the fixture again
      const here = url => url.pathname === path;
      await context.route(here, reply);
      return () => context.unroute(here);
    };
    const question = main.getByRole('textbox', { name: 'Domanda', exact: true });
    const ask = page.getByRole('button', { name: 'Chiedi', exact: true });
    const answer = main.getByRole('log', { name: 'Domande al motore', exact: true });
    await choose('Vai a Motore e domande');
    await main.getByRole('region', { name: 'Motore e domande', exact: true }).waitFor();
    await page.keyboard.press('Control+f');
    await page.getByText('Questa vista non ha una ricerca.').last().waitFor();
    // Without a repository, or an engine, nothing can be asked, and why is beside the button.
    await serve({ context: null, job: { state: 'idle' } });
    await page.getByText('Seleziona prima una repository.', { exact: true }).waitFor();
    assert.deepEqual([await question.isDisabled(), await ask.isDisabled()], [true, true]);
    await serve({ engine: { engine: null, engines: ['claude_code'] } });
    const choice = page.getByText('Scegli e salva prima un motore.', { exact: true });
    await choice.waitFor();
    assert.deepEqual([await question.isDisabled(), await ask.isDisabled()], [true, true]);
    await serve({});
    await choice.waitFor({ state: 'detached' });
    await main.getByText('Il motore usa il run demo di demo/shop.', { exact: true }).waitFor();
    await main.getByText('Chiedi al codice', { exact: true }).waitFor();
    // A ready question is written in the field, and sent by the person.
    await main.getByRole('button', { name: 'Quali sono i punti d’ingresso del progetto?', exact: true }).click();
    assert.equal(await question.inputValue(), 'Quali sono i punti d’ingresso del progetto?');
    assert.equal(askRequests.length, 0);
    // The question and its answer, with the tools used.
    await question.fill('Dove si firma il token?');
    await ask.click();
    const text = answer.getByRole('article').getByRole('paragraph').filter({ hasText: 'Lo firma auth.ts' });
    await text.waitFor();
    assert.match(await answer.innerText(), /Dove si firma il token\?[\s\S]*cerca[\s\S]*token[\s\S]*Lo firma auth\.ts/);
    assert.ok(await selectable(text));
    assert.equal(await question.inputValue(), '');  // sent and gone
    // While the engine answers, Enter keeps the text and sends nothing a second time.
    assert.equal(askRequests.length, 1);
    const working = page.getByText('Il motore sta rispondendo.', { exact: true });
    await serve({ asked: { state: 'running', question: 'Dove si firma il token?' } });
    await working.waitFor();
    await question.fill('E chi lo verifica?');
    await question.press('Enter');
    await page.waitForTimeout(300);
    assert.deepEqual([askRequests.length, await question.inputValue()], [1, 'E chi lo verifica?']);
    await serve({ asked: { state: 'done', question: 'Dove si firma il token?' } });
    await working.waitFor({ state: 'detached' });
    // An engine at work (stoppable), then one that failed: ResponseStream shows waiting text, stop control, cause, and retry.
    let leave = await answered('/api/app/answer', route => route.fulfill({ json: { events: [], next: 0, state: 'running', text: '', cause: null } }));
    await ask.click();
    await answer.getByText('Scrittura in corso…', { exact: true }).waitFor();
    const stopped = page.waitForResponse(response => new URL(response.url()).pathname === '/api/app/ask/stop');
    await answer.getByRole('button', { name: /^Interrompi/ }).click();
    await stopped;
    assert.equal(stopAskRequests.length, 1);
    await answer.getByText('E chi lo verifica?', { exact: true }).waitFor();
    const leaveWorking = leave;
    leave = await answered('/api/app/answer', route => route.fulfill({ json: { events: [], next: 0, state: 'failed', text: '', cause: 'il motore si è fermato' } }));
    await answer.getByText('il motore si è fermato', { exact: true }).waitFor();
    await answer.getByRole('button', { name: 'Riprova', exact: true }).waitFor();
    assert.match(await answer.innerText(), /il motore si è fermato[\s\S]*Errore/);
    assert.equal(askRequests.length, 2);
    await leave();
    await leaveWorking();
    // The engine: a remote API endpoint has protocol, address, model, effort and key; a local harness has an optional model and no address or key.
    await serve({ engine: { engine: 'remote', engines: ['claude_code', 'remote'], protocol: 'openai-chat', protocols: ['openai-chat', 'openai-responses', 'anthropic'], api_key: 'set', base_url: 'https://api.test/v1', model: 'm' } });
    const engine = main.getByRole('combobox', { name: 'Motore', exact: true });
    assert.match(await engine.innerText(), /Claude Code/);
    assert.deepEqual([
      await field('Indirizzo dell’endpoint').count(),
      await field('Chiave').count(),
      await field('Modello').count(),
      await main.getByRole('combobox', { name: 'Protocollo', exact: true }).count(),
      await main.getByRole('combobox', { name: 'Installazione (Vago)', exact: true }).count(),
      await main.getByRole('combobox', { name: 'Effort', exact: true }).count(),
    ], [0, 0, 1, 0, 1, 1]);
    await engine.click();
    await page.getByRole('option', { name: 'Servizio API' }).click();
    for (const label of ['Indirizzo dell’endpoint', 'Modello', 'Chiave', 'Domanda']) await field(label).waitFor();
    await main.getByRole('combobox', { name: 'Protocollo', exact: true }).waitFor();
    await main.getByRole('combobox', { name: 'Effort', exact: true }).waitFor();
    await main.getByText('Chiave impostata: lasciare vuoto per tenerla.', { exact: true }).waitFor();
    assert.deepEqual([await field('Chiave').getAttribute('type'), await field('Chiave').getAttribute('autocomplete')], ['password', 'new-password']);  // no saved password is filled in
    // The key's removal is confirmed, from «Annulla»: Escape and it leave the key, and the focus goes back.
    const forget = button('Rimuovi la chiave');
    const sure = page.getByRole('dialog', { name: 'Rimuovere la chiave?' });
    for (const cancel of [() => page.keyboard.press('Escape'), () => sure.getByRole('button', { name: 'Annulla', exact: true }).click()]) {
      await forget.click();
      await sure.waitFor();
      await focusOn('Annulla');
      await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));  // a dialog hears Escape from the frame after it opens
      assert.match(await sure.innerText(), /deposito delle credenziali[\s\S]*non si può recuperare/);
      await cancel();
      await sure.waitFor({ state: 'detached' });
      await focusOn('Rimuovi la chiave');
    }
    assert.equal(engineRequests.length, 0);
    await forget.click();
    await sure.getByRole('button', { name: 'Rimuovi la chiave', exact: true }).click();
    await said('Chiave rimossa.').waitFor();
    assert.deepEqual(engineRequests, [{ api_key: '' }]);
    await forget.waitFor({ state: 'detached' });  // the button is gone: the focus is in the key's field
    await page.waitForFunction(() => document.activeElement?.getAttribute('type') === 'password');
    await main.getByText('Va nel deposito delle credenziali del sistema.', { exact: true }).waitFor();
    // The engine is tried: the button is busy, and what came of it is said.
    const probe = button('Prova il motore');
    leave = await answered('/api/app/probe', async route => {
      await new Promise(resolve => setTimeout(resolve, 1000));
      await route.fulfill({ json: { engine: 'remote', reachable: true, tools: null } });
    });
    await probe.click();
    await busyNow(probe);
    await said('Prova in corso…').waitFor();
    await said('remote: risponde, strumenti tramite MCP.').waitFor();
    await leave();
    leave = await answered('/api/app/probe', route => route.fulfill({ json: { engine: 'remote', reachable: false, tools: null, detail: 'rifiutato' } }));
    await probe.click();
    await wrong('remote: non risponde. rifiutato').waitFor();
    await leave();
    // The form is saved, and the key is not kept in the page.
    await field('Indirizzo dell’endpoint').fill('https://api.test/v1');
    await field('Modello').fill('m');
    await field('Chiave').fill('segreta');
    await field('Chiave').press('Enter');
    await said('Motore salvato.').waitFor();
    assert.deepEqual(engineRequests.slice(1), [{ engine: 'remote', base_url: 'https://api.test/v1', model: 'm', api_key: 'segreta' }]);
    assert.equal(await field('Chiave').inputValue(), '');
    // Saved again: the same words are a new note, so they are announced again.
    const once = await said('Motore salvato.').getByText('Motore salvato.').first().elementHandle();
    await button('Salva').click();
    await page.waitForFunction(note => !note.isConnected, once);
    await said('Motore salvato.').waitFor();
    await page.setViewportSize({ width: 390, height: 820 });
    assert.deepEqual([await ask.isVisible(), await fits()], [true, true]);
    await page.setViewportSize({ width: 1280, height: 850 });
  }

  // The Codebase Map (served via /api/view and /api/flow, never /data/visual.json).
  const nav = page.getByRole('navigation', { name: 'Mappa' });
  const row = name => nav.getByRole('button', { name });
  const elements = nav.getByRole('list', { name: 'Elementi visibili', exact: true });
  const whole = row('Tutta la mappa');
  const info = page.getByRole('complementary', { name: 'Informazioni sul progetto' });
  const details = page.getByRole('complementary', { name: 'Dettaglio' });
  const flowPanel = page.getByRole('complementary', { name: 'Flusso', exact: true });
  const infoButton = main.getByRole('button', { name: 'Informazioni sul progetto' });
  const search = main.getByLabel('Cerca per nome');
  const closeIn = region => region.getByRole('button', { name: 'Chiudi', exact: true }).click();
  // The canvas is a group named by the page; a node is a button named by its name, its step, «esterno», what it contains and its kind.
  const canvas = main.getByRole('group', { name: 'Naviga il grafo', exact: true });
  const thing = name => canvas.getByRole('button', { name: new RegExp(`^${name},`) });
  // A group: the arrow that opens it in place, the one that closes it, and its frame once open (no Entra).
  const onGroup = action => name => canvas.getByRole('button', { name: `${action} ${name}`, exact: true });
  const [opens, closes] = ['Apri', 'Chiudi'].map(onGroup);
  const frame = name => canvas.getByRole('group', { name: new RegExp(`^${name}, aperto, contiene`) });
  const kinds = main.getByRole('list', { name: 'Tipi di nodo e di linea', exact: true });
  const kindOfLine = text => kinds.getByRole('listitem').filter({ hasText: text });
  const busy = main.locator('[aria-busy="true"]');
  const focusOn = start => page.waitForFunction(text => document.activeElement?.getAttribute('aria-label')?.startsWith(text), start);
  const frames = count => page.evaluate(left => new Promise(done => {
    const next = () => { left -= 1; if (left < 0) done(); else requestAnimationFrame(next); };
    next();
  }), count);
  const until = async (holds, what) => {
    for (const end = Date.now() + 8000; !await holds(); await frames(1)) assert.ok(Date.now() < end, what);
  };
  // What is on the canvas, and nothing on it moving (the view and the things glide for a fifth of a second).
  const rest = async () => {
    let last = '';
    await until(async () => {
      const now = JSON.stringify(await canvas.getByRole('button').evaluateAll(all => all.map(el => { const { x, y, width } = el.getBoundingClientRect(); return [x, y, width].map(Math.round); })));
      const same = now === last;
      last = now;
      if (!same) await frames(15);
      return same;
    }, 'the canvas at rest');
  };
  const inSight = async name => {
    const [box, node] = await Promise.all([canvas.boundingBox(), thing(name).boundingBox({ timeout: 200 }).catch(() => null)]);
    return !!node && node.x >= box.x && node.x + node.width <= box.x + box.width && node.y >= box.y && node.y + node.height <= box.y + box.height;
  };
  const comes = (name, wanted = true) => until(async () => await inSight(name) === wanted, `${name} ${wanted ? 'in' : 'out of'} sight`);
  const viewAt = async name => {
    const [box, node] = await Promise.all([canvas.boundingBox(), thing(name).boundingBox()]);
    return [node.x - box.x, node.y - box.y, node.width].map(Math.round);
  };
  const fitAll = async () => {
    await canvas.getByRole('button', { name: 'Inquadra tutto', exact: true }).click();
    await rest();
  };
  const panAway = async () => {
    await fitAll();
    await canvas.scrollIntoViewIfNeeded();
    const { x, y, width, height } = await canvas.boundingBox();
    for (let drags = 0; drags < 2; drags += 1) {
      await page.mouse.move(x + 8, y + 8);
      await page.mouse.down();
      await page.mouse.move(x + width / 2, y + height / 2, { steps: 4 });
      await page.mouse.move(x + width - 12, y + height - 12, { steps: 4 });
      await page.mouse.up();
    }
  };
  const logoIn = async where => await where.locator('img').count() === 1 && where.locator('img').evaluate(img => img.complete && img.naturalWidth > 0);
  const wide = 1720;
  // The layout can be held, so that a test sees what the page does while it waits for one.
  await page.addInitScript(() => {
    const post = Worker.prototype.postMessage;
    Worker.prototype.postMessage = function (...message) {
      if (window.holdLayout) window.heldLayout = () => post.apply(this, message);
      else post.apply(this, message);
    };
  });
  await page.setViewportSize({ width: wide, height: 850 });
  mode.exportBroken = true;  // an unreadable view: the page waits, retries on 503 busy, then says what failed, with Riprova
  mode.exportBusy = 1;
  mode.exportDelay = 1000;
  await page.goto('http://daodan.test/');
  assert.equal(await page.title(), 'Daodan · Mappa');
  await main.getByRole('progressbar', { name: 'Carico la mappa…' }).waitFor();
  await line('Carico la mappa…').waitFor();
  await nav.getByText('In attesa della mappa.').waitFor();
  assert.equal(await busy.count(), 1);
  const unreadable = main.getByRole('alert');
  await page.getByText('Daodan è occupato, riprovo', { exact: true }).waitFor();
  assert.equal(await unreadable.count(), 0);
  await unreadable.waitFor();
  assert.equal(mode.exportBusy, 0);
  assert.match(await unreadable.innerText(), /Errore[\s\S]*Vista non leggibile[\s\S]*Riprova/);
  await line('Vista non leggibile').waitFor();
  assert.ok(await selectable(unreadable.getByText('«nodes» non è un elenco')));
  await nav.getByText('Nessuna mappa: la vista non si legge.').waitFor();
  assert.equal(await nav.getByText('In attesa della mappa.').count(), 0);
  for (const control of [search, infoButton]) assert.ok(await control.isDisabled());
  assert.equal(await busy.count(), 0);
  // Removed controls stay absent: no Logica/Fisica, no Su, no Apri altro export, no Tipo di entità.
  assert.equal(await page.getByRole('button', { name: /^Logica$/ }).count(), 0);
  assert.equal(await page.getByRole('button', { name: /^Fisica$/ }).count(), 0);
  assert.equal(await main.getByRole('button', { name: 'Su', exact: true }).count(), 0);
  assert.equal(await main.getByRole('button', { name: 'Apri altro export' }).count(), 0);
  assert.equal(await main.getByRole('combobox', { name: 'Tipo di entità' }).count(), 0);
  mode.exportBroken = false;
  mode.exportDelay = 0;
  mode.layoutLost = true;  // a layout that does not come: the canvas waits, then says what failed, with Riprova
  await unreadable.getByRole('button', { name: 'Riprova' }).click();
  await line('shop · run fixture').waitFor();
  await main.getByRole('progressbar', { name: 'Dispongo il grafo…' }).waitFor();
  await main.getByText('Codice · Fisico · Dispongo il grafo…', { exact: true }).waitFor();
  await line('Dispongo il grafo…').waitFor();
  assert.deepEqual([await unreadable.count(), await busy.count(), await canvas.count()], [0, 1, 0]);
  await unreadable.waitFor();
  assert.match(await unreadable.innerText(), /Errore[\s\S]*Impossibile disporre il grafo[\s\S]*5000 ms[\s\S]*Riprova/);
  mode.layoutLost = false;
  await unreadable.getByRole('button', { name: 'Riprova' }).click();
  await thing('web').waitFor({ timeout: 15000 });
  assert.deepEqual([await unreadable.count(), await busy.count()], [0, 0]);
  // The map never requests /data/visual.json to draw.
  assert.deepEqual(visualJsonRequests, []);
  await schemeIs(page, 'dark');
  const foot = page.getByRole('contentinfo');
  assert.match(await foot.innerText(), /\d+ nodi · \d+ file/);
  const keys = await foot.getByRole('list', { name: 'Tasti' }).innerText();
  assert.match(keys, /Ctrl\s*F[\s\S]*Cerca in questa vista[\s\S]*F6[\s\S]*Regione successiva/);
  assert.doesNotMatch(keys, /Ctrl\s*K/);
  assert.match(await page.getByRole('button', { name: 'Comandi', exact: true }).innerText(), /Ctrl\s*K/);
  // One panel, single Mappa view, with levels and counts beside its title.
  const panel = main.getByRole('region', { name: 'Mappa', exact: true });
  await panel.getByText('Codice · Fisico · 8 nodi · 7 relazioni visibili', { exact: true }).waitFor();
  assert.ok(await main.getByRole('button', { name: 'Azzera filtri', exact: true }).first().isDisabled());
  assert.ok((await canvas.boundingBox()).height >= 320);
  assert.equal(await canvas.getAttribute('aria-roledescription'), 'grafo');
  for (const name of ['Ingrandisci', 'Riduci', 'Inquadra tutto']) await canvas.getByRole('button', { name, exact: true }).waitFor();
  await canvas.getByRole('button', { name: 'web, contiene 3 elementi, componente', exact: true }).waitFor();
  assert.equal(await canvas.getByRole('button', { name: /^Entra in / }).count(), 0);
  assert.match(await kinds.innerText(), /Relazioni\s*6[\s\S]*Osservata in esecuzione\s*1/);
  // Logos on nodes and sidebar rows; missing logo falls back to species icon.
  await until(() => logoIn(thing('card payment provider')), 'the logo on its node');
  await until(() => logoIn(row(/^card payment provider/)), 'the logo on its row');
  await until(() => logoIn(thing('web')), 'the logo of its framework on the node of a group');
  await until(() => logoIn(row(/^web/)), 'the logo of its framework on the row of a group');
  for (const where of [thing('API gateway'), row(/^API gateway/)]) {
    await until(async () => await where.locator('img').count() === 0 && await where.locator('svg').count() > 0, 'the icon of what has no logo');
  }
  assert.deepEqual([...new Set(marksAsked)].sort(), ['?id=gone', '?id=react', '?id=stripe']);
  // Selecting a node opens details; Escape or clicking background clears it.
  await thing('web').click();
  await details.getByRole('heading', { name: 'web', exact: true }).waitFor();
  await thing('web').and(page.locator('[aria-current="true"]')).waitFor();
  assert.equal(await canvas.locator('[aria-current]').count(), 1);
  await thing('web').focus();
  await page.keyboard.press('Escape');
  await details.waitFor({ state: 'hidden' });
  await canvas.locator('[aria-current]').waitFor({ state: 'detached' });
  await thing('server').click();
  await details.getByRole('heading', { name: 'server', exact: true }).waitFor();
  await details.getByText('Analisi passiva completa · medio 1', { exact: true }).waitFor();
  await details.getByRole('list', { name: 'Evidenze', exact: true })
    .getByText('ZAP 10020-1 · Anti-clickjacking Header · rischio medio · GET /', { exact: true }).waitFor();
  await canvas.click({ position: { x: 8, y: 8 } });
  await details.waitFor({ state: 'hidden' });
  // By keyboard: arrows follow lines, Enter chooses, Tab reaches Apri and opens the group in place.
  await thing('web').focus();
  for (const [key, name] of [['ArrowRight', 'server,'], ['ArrowLeft', 'web,'], ['ArrowRight', 'server,']]) {
    await page.keyboard.press(key);
    await focusOn(name);
  }
  await page.keyboard.press('Enter');
  await details.getByRole('heading', { name: 'server', exact: true }).waitFor();
  await until(() => opens('server').evaluate(el => el.tabIndex === 0), 'the arrow of the chosen group on the way of Tab');
  await page.keyboard.press('Tab');
  await focusOn('Apri server');
  await page.keyboard.press('Enter');
  await frame('server').waitFor();
  await thing('routes.ts').waitFor();
  await closes('server').click();
  await frame('server').waitFor({ state: 'detached' });
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  await fitAll();
  // Opening a group asks /api/view with that group id, focuses it in place and keeps the rest in the map.
  const askedBefore = viewRequests.length;
  await opens('web').click();
  await frame('web').waitFor();
  await rest();
  assert.ok(viewRequests.slice(askedBefore).some(req => JSON.stringify(req.open) === '["component:web"]'), 'opening requests /api/view with component:web');
  for (const name of ['checkout.tsx', 'api.ts', 'money.ts']) await comes(name);
  await fitAll();
  for (const name of ['checkout.tsx', 'api.ts', 'money.ts', 'server', 'card payment provider', 'Cliente']) await thing(name).waitFor();
  await panel.getByText(/^Codice · Fisico · 10 nodi · /).waitFor();
  assert.equal(await details.count(), 0);
  const inFrame = async (name, group) => {
    const [a, b] = await Promise.all([frame(group).boundingBox(), thing(name).boundingBox()]);
    return b.x >= a.x && b.y > a.y && b.x + b.width <= a.x + a.width + 1 && b.y + b.height <= a.y + a.height + 1;
  };
  assert.deepEqual([await inFrame('checkout.tsx', 'web'), await inFrame('money.ts', 'web'), await inFrame('server', 'web')], [true, true, false]);
  assert.equal(await elements.getByText('file · in web', { exact: true }).count(), 3);
  await opens('checkout.tsx').click();  // nested group in place
  await frame('checkout.tsx').waitFor();
  await comes('pay');  // Keep the focus on the opened group: fitting the whole graph can take it out of view.
  await rest();
  assert.ok(await inFrame('pay', 'checkout.tsx') && await inFrame('api.ts', 'web'));
  await thing('pay').click();
  await details.getByRole('heading', { name: 'pay', exact: true }).waitFor();
  await fitAll();
  await row('Chiudi checkout.tsx').click();  // closing lifts selection to the closed group that now stands for it
  await frame('checkout.tsx').waitFor({ state: 'detached' });
  await thing('checkout.tsx').and(page.locator('[aria-current="true"]')).waitFor();
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  // A text search matching a child inside an open group keeps its frame.
  await search.fill('checkout');
  await thing('server').waitFor({ state: 'detached' });
  assert.ok(await frame('web').isVisible() && await thing('checkout.tsx').isVisible());
  await search.fill('');
  await fitAll();
  await thing('server').waitFor();
  // Closing by arrow restores the closed view; double-click and sidebar/inspector controls also toggle in place.
  await closes('web').click();
  await frame('web').waitFor({ state: 'detached' });
  await thing('checkout.tsx').waitFor({ state: 'detached' });
  await panel.getByText('Codice · Fisico · 8 nodi · 7 relazioni visibili', { exact: true }).waitFor();
  await thing('web').dblclick();
  await frame('web').waitFor();
  await row('Chiudi web').click();
  await frame('web').waitFor({ state: 'detached' });
  await row('Apri web').click();
  await frame('web').waitFor();
  await row(/^web/).click();
  await details.getByRole('button', { name: 'Chiudi web', exact: true }).click();
  await frame('web').waitFor({ state: 'detached' });
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  await fitAll();
  // Nature filter on the map (T2.D.7): highlight dims non-matching nodes with lit counts, absent nature shows a Note,
  // inverting open/filter in hide mode produces the exact same canvas, via edges open hidden-node details, and choices persist across reloads.
  const natureBtn = name => main.getByRole('button', { name, exact: true });
  const pickNature = async (menuName, label) => {
    await natureBtn(menuName).click();
    await page.getByRole('menuitemcheckbox', { name: label, exact: true }).click();
    await page.keyboard.press('Escape');
  };
  const canvasSnapshot = async () => ({
    nodes: await canvas.locator('[data-slot="graph-node"]').evaluateAll(els => els.map(el => el.getAttribute('data-node-id')).sort()),
    edges: await canvas.locator('.react-flow__edge').evaluateAll(els => els.map(el => el.getAttribute('data-id')).sort()),
  });
  const beforeNature = viewRequests.length;
  await pickNature('Nature', 'Codice');
  await canvas.getByRole('button', { name: 'web, contiene 3 elementi, 3 di natura codice · componente', exact: true }).waitFor();
  assert.ok(viewRequests.slice(beforeNature).some(req => JSON.stringify(req.natures) === '["codice"]' && req.mode === 'highlight'));
  assert.equal(await thing('web').evaluate(el => el.hasAttribute('data-dimmed')), false);
  await thing('Cliente').and(page.locator('[data-dimmed]')).waitFor();
  await thing('API gateway').and(page.locator('[data-dimmed]')).waitFor();
  await pickNature('Nature (1)', 'Dati');
  await main.getByText('Nessun nodo di natura dati').waitFor();
  await pickNature('Nature (2)', 'Dati');
  await main.getByText('Nessun nodo di natura dati').waitFor({ state: 'detached' });
  // Hide mode: opening a group shows only matching children, and inverting open vs filter produces the exact same canvas.
  await natureBtn('Nascondi').click();
  await thing('Cliente').waitFor({ state: 'detached' });
  await thing('web').waitFor();
  await thing('server').waitFor();
  await opens('web').click();
  await frame('web').waitFor();
  await fitAll();
  for (const name of ['checkout.tsx', 'api.ts', 'money.ts', 'server']) await thing(name).waitFor();
  assert.equal(await thing('Cliente').count(), 0);
  const filterThenOpen = await canvasSnapshot();
  await closes('web').click();
  await frame('web').waitFor({ state: 'detached' });
  await main.getByRole('button', { name: 'Azzera filtri', exact: true }).first().click();
  await thing('Cliente').waitFor();
  await fitAll();
  await opens('web').click();
  await frame('web').waitFor();
  await pickNature('Nature', 'Codice');
  await thing('Cliente').waitFor({ state: 'detached' });
  await fitAll();
  const openThenFilter = await canvasSnapshot();
  assert.deepEqual(openThenFilter, filterThenOpen);
  await closes('web').click();
  await frame('web').waitFor({ state: 'detached' });
  await main.getByRole('button', { name: 'Azzera filtri', exact: true }).first().click();
  await fitAll();
  // Contracted `… via` edge in hide mode: label shows «attraverso N», selecting it opens hidden nodes and intermediate proofs in the inspector.
  await natureBtn('Nature').click();
  await page.getByRole('menuitemcheckbox', { name: 'Persone', exact: true }).click();
  await page.getByRole('menuitemcheckbox', { name: 'Logico', exact: true }).click();
  await page.keyboard.press('Escape');
  await thing('web').waitFor({ state: 'detached' });
  await thing('Cliente').waitFor();
  await thing('API gateway').waitFor();
  await fitAll();
  const viaEdge = canvas.getByRole('button', { name: /^Cliente verso API gateway, attraverso 1/ });
  await viaEdge.waitFor();
  await viaEdge.focus();
  await page.keyboard.press('Enter');
  const edgeDetails = page.getByRole('complementary', { name: 'Relazione', exact: true });
  await edgeDetails.getByRole('heading', { name: 'Cliente → API gateway', exact: true }).waitFor();
  assert.match(await edgeDetails.innerText(), /1 nodo nascosto[\s\S]*Nodi nascosti attraversati[\s\S]*web[\s\S]*Passaggi intermedi[\s\S]*web\/checkout\.tsx:12[\s\S]*web\/api\.ts:8/);
  await closeIn(edgeDetails);
  await edgeDetails.waitFor({ state: 'hidden' });
  // Nature choices persist across reload (`daodan-map-v1`).
  await page.reload();
  await canvas.waitFor();
  await thing('Cliente').waitFor();
  await natureBtn('Nature (2)').waitFor();
  assert.equal(await natureBtn('Nascondi').getAttribute('aria-pressed'), 'true');
  assert.equal(await thing('web').count(), 0);
  await main.getByRole('button', { name: 'Azzera filtri', exact: true }).first().click();
  await natureBtn('Evidenzia').click();
  await panel.getByText('Codice · Fisico · 8 nodi · 7 relazioni visibili', { exact: true }).waitFor();
  await fitAll();
  // Large group blocks on the map (T2.D.8): 432 files open as 300 + «altri 132», expanding the block loads all 432,
  // and closing the parent group clears the block id from open with no server refusal or warning.
  mode.bigGroup = true;
  const beforeBigMap = viewRequests.length;
  await opens('server').click();
  await frame('server').waitFor();
  await panel.getByText('Codice · Fisico · 308 nodi · 7 relazioni visibili', { exact: true }).waitFor();
  await canvas.getByRole('button', { name: 'altri 132, contiene 132 elementi, gruppo', exact: true }).waitFor();
  await opens('altri 132').click();
  await panel.getByText('Codice · Fisico · 439 nodi · 7 relazioni visibili', { exact: true }).waitFor();
  await opens('altri 132').waitFor({ state: 'detached' });
  mode.bigGroup = false;
  await closes('server').click();
  await frame('server').waitFor({ state: 'detached' });
  await panel.getByText('Codice · Fisico · 8 nodi · 7 relazioni visibili', { exact: true }).waitFor();
  assert.equal(await main.getByRole('alert').count(), 0);
  assert.equal(await main.getByText(/no group to open/).count(), 0);
  assert.deepEqual(viewRequests.slice(beforeBigMap).map(r => r.open), [['component:server'], ['component:server', 'more:component:server#1'], []]);
  await fitAll();
  // Compact view on the map (T2.D.10): smaller logo/icon + name nodes without second line, persisted in daodan-map-v1.
  // How the nodes are drawn is in the popover «Vista», with the minimap.
  const mapView = main.getByRole('button', { name: /^Vista\b/ });
  const compactMap = page.getByRole('button', { name: 'Compatta', exact: true });
  const fullMap = page.getByRole('button', { name: 'Estesa', exact: true });
  await mapView.click();
  await compactMap.click();
  await canvas.and(page.locator('[data-compact]')).waitFor();
  await canvas.getByRole('button', { name: 'web, contiene 3 elementi', exact: true }).waitFor();
  assert.equal(await canvas.getByText('componente', { exact: true }).count(), 0);
  assert.equal(await compactMap.getAttribute('aria-pressed'), 'true');
  await page.reload();
  await canvas.and(page.locator('[data-compact]')).waitFor();
  await canvas.getByRole('button', { name: 'web, contiene 3 elementi', exact: true }).waitFor();
  await mapView.click();
  assert.equal(await compactMap.getAttribute('aria-pressed'), 'true');
  await fullMap.click();
  await page.keyboard.press('Escape');
  await canvas.and(page.locator(':not([data-compact])')).waitFor();
  await canvas.getByRole('button', { name: 'web, contiene 3 elementi, componente', exact: true }).waitFor();
  // Renamed node on the map (T2.D.13): search finds both names and NodeDetails shows «Nome dell’analisi».
  mode.mapRenamed = { manual: 'Pagamenti', original: 'MotoreOrdini' };
  await page.reload();
  await thing('Pagamenti').waitFor();
  await search.fill('Pagamenti');
  await thing('web').waitFor({ state: 'detached' });
  await thing('Pagamenti').waitFor();
  await search.fill('MotoreOrdini');
  await thing('web').waitFor({ state: 'detached' });
  await thing('Pagamenti').waitFor();
  await search.fill('');
  await thing('web').waitFor();
  await thing('Pagamenti').click();
  await details.getByRole('heading', { name: 'Pagamenti', exact: true }).waitFor();
  assert.match(await details.innerText(), /Tipo\s+componente[\s\S]*Posizione\s+interno[\s\S]*Nome dell’analisi\s+MotoreOrdini/);
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  mode.mapRenamed = null;
  // Profile selector, order invariance (map-model.md, «Depth: opening and closing»), and flow
  // divergences (map-model.md, «Following a flow across groups») on the map (T2.F.5).
  mode.profiles = true;
  await page.reload();
  await thing('server').waitFor();
  const profilePicker = panel.getByRole('combobox', { name: 'Profilo', exact: true });
  const pickProfile = async option => {
    await profilePicker.click();
    await page.getByRole('option', { name: option, exact: true }).click();
  };
  await profilePicker.waitFor();
  assert.match(await profilePicker.innerText(), /Tutti i profili/);
  await canvas.locator('.react-flow__edge[data-id="e:server->stripe @kubernetes-manifests"]').waitFor({ state: 'attached' });
  await canvas.locator('.react-flow__edge[data-id="e:server->orders @ledgermonolith"]').waitFor({ state: 'attached' });
  // Order invariance: select profile then open group === open group then select profile.
  const fitAllUnculled = async () => {
    await fitAll();
    const zoomOut = canvas.getByRole('button', { name: 'Riduci', exact: true });
    for (let n = 0; n < 3; n += 1) await zoomOut.click();
    await rest();
  };
  await pickProfile('kubernetes-manifests');
  await canvas.locator('.react-flow__edge[data-id="e:server->orders @ledgermonolith"]').waitFor({ state: 'detached' });
  await opens('web').click();
  await frame('web').waitFor();
  await rest();
  await fitAllUnculled();
  const profileThenOpen = await canvasSnapshot();
  assert.equal(profileThenOpen.nodes.length, 11);
  await closes('web').click();
  await frame('web').waitFor({ state: 'detached' });
  await rest();
  await fitAll();
  await pickProfile('Tutti i profili');
  await canvas.locator('.react-flow__edge[data-id="e:server->orders @ledgermonolith"]').waitFor({ state: 'attached' });
  await opens('web').click();
  await frame('web').waitFor();
  await rest();
  await pickProfile('kubernetes-manifests');
  await canvas.locator('.react-flow__edge[data-id="e:server->orders @ledgermonolith"]').waitFor({ state: 'detached' });
  await rest();
  await fitAllUnculled();
  const openThenProfile = await canvasSnapshot();
  assert.deepEqual(profileThenOpen, openThenProfile);
  await closes('web').click();
  await frame('web').waitFor({ state: 'detached' });
  await rest();
  await fitAll();
  await pickProfile('Tutti i profili');
  await canvas.locator('.react-flow__edge[data-id="e:server->orders @ledgermonolith"]').waitFor({ state: 'attached' });
  // Flow divergence: shows both branches' config/code sites and declared grade, and switches profile from branch action.
  const payDiv = row(/^pay[\s\S]*1 divergenza/);
  await payDiv.click();
  const mapDivList = flowPanel.getByRole('list', { name: 'Divergenze tra profili', exact: true });
  await mapDivList.waitFor();
  await mapDivList.getByRole('button', { name: /^server · 2 rami/ }).click();
  const mapDivDetail = flowPanel.getByRole('region', { name: 'Divergenza: server', exact: true });
  await mapDivDetail.waitFor();
  const mapDivText = await mapDivDetail.innerText();
  assert.match(mapDivText, /kubernetes-manifests[\s\S]*kubernetes-manifests\/config\.yaml:28[\s\S]*server\/payments\.ts:22[\s\S]*dichiarata/);
  assert.match(mapDivText, /ledgermonolith[\s\S]*src\/ledgermonolith\/config\.yaml:31[\s\S]*server\/payments\.ts:22[\s\S]*dichiarata/);
  await mapDivDetail.getByRole('button', { name: 'Mostra profilo ledgermonolith', exact: true }).click();
  await canvas.locator('.react-flow__edge[data-id="e:server->stripe @kubernetes-manifests"]').waitFor({ state: 'detached' });
  await canvas.locator('.react-flow__edge[data-id="e:server->orders @ledgermonolith"]').waitFor({ state: 'attached' });
  assert.match(await profilePicker.innerText(), /ledgermonolith/);
  await mapDivDetail.getByRole('button', { name: 'Tutti i profili', exact: true }).click();
  await canvas.locator('.react-flow__edge[data-id="e:server->stripe @kubernetes-manifests"]').waitFor({ state: 'attached' });
  mode.profiles = false;
  await page.reload();
  await thing('server').waitFor();
  await fitAll();
  // A thing moves from the keyboard, and Riordina puts it back.
  await thing('Cliente').waitFor();
  await rest();
  const reset = canvas.getByRole('button', { name: 'Riordina', exact: true });
  const start = await viewAt('Cliente');
  assert.equal(await reset.count(), 0);
  await thing('Cliente').focus();
  await page.keyboard.press('Alt+ArrowDown');
  await line(/^Cliente spostato a /).waitFor();
  await reset.waitFor();
  await until(async () => (await viewAt('Cliente'))[1] > start[1], 'a moved thing');
  await reset.click();
  await reset.waitFor({ state: 'detached' });
  await rest();
  assert.deepEqual(await viewAt('Cliente'), start);
  // Motion glides unless prefers-reduced-motion is active.
  await page.evaluate(label => document.addEventListener('transitionrun', event => {
    if (event.propertyName === 'transform' && event.target.closest(`[aria-label="${label}"]`)) window.glided = true;
  }, true), 'Naviga il grafo');
  for (const reducedMotion of ['reduce', 'no-preference']) {
    await page.emulateMedia({ reducedMotion });
    await page.evaluate(() => { window.glided = false; });
    await opens('web').click();
    await frame('web').waitFor();
    await rest();
    assert.equal(await page.evaluate(() => window.glided), reducedMotion !== 'reduce', reducedMotion);
    await closes('web').click();
    await frame('web').waitFor({ state: 'detached' });
    await rest();
  }
  await fitAll();
  // The skip link goes to the content.
  await page.getByRole('link', { name: 'Vai al contenuto' }).press('Enter');
  await page.waitForFunction(() => document.activeElement?.tagName === 'MAIN');
  // The palette, by its key and by its button; its Escape closes it and nothing else.
  await page.getByRole('button', { name: 'Comandi', exact: true }).click();
  await palette.waitFor();
  await page.keyboard.press('Escape');
  await palette.waitFor({ state: 'detached' });
  // Project information in the inspector.
  assert.equal(await info.count(), 0);
  await infoButton.click();
  await info.waitFor();
  await main.getByRole('button', { name: 'Informazioni sul progetto', pressed: true }).waitFor();
  assert.match(await info.innerText(), /shop[\s\S]*File analizzati[\s\S]*Tecnologie[\s\S]*React[\s\S]*framework[\s\S]*web\/checkout\.tsx/);
  assert.ok(await selectable(info.getByText('web/checkout.tsx', { exact: true })));
  await until(() => logoIn(info.getByRole('term').filter({ hasText: 'React' })), 'the logo of a technology');
  assert.equal(await info.getByRole('list', { name: 'File di React' }).getByRole('listitem').count(), 8);
  await info.getByRole('button', { name: 'Altri 2 file' }).click();
  await info.getByRole('list', { name: 'Altri 2 file' }).getByText('web/part8.tsx').waitFor();
  await page.keyboard.press('Control+k');
  await palette.waitFor();
  await page.keyboard.press('Escape');
  await palette.waitFor({ state: 'detached' });
  assert.ok(await info.isVisible());
  await page.keyboard.press('Escape');
  await info.waitFor({ state: 'hidden' });
  await choose('Informazioni sul progetto');
  await info.waitFor();
  await closeIn(info);
  await info.waitFor({ state: 'hidden' });
  await infoButton.click();
  await info.waitFor();
  await infoButton.click();
  await info.waitFor({ state: 'hidden' });
  // Flows in the sidebar, read from /api/flow.
  const current = locator => locator.getAttribute('aria-current');
  assert.equal(await current(whole), 'page');
  const pay = row(/^pay\b.*\b8\s*passi$/);
  await pay.click();
  await flowPanel.getByRole('heading', { name: 'pay', exact: true }).waitFor();
  assert.deepEqual([await current(pay), await pay.getAttribute('aria-pressed'), await current(whole)], ['page', null, null]);
  const steps = flowPanel.getByRole('list', { name: 'Passi del flusso', exact: true }).getByRole('listitem');
  assert.equal(await steps.count(), 8);
  assert.match(await steps.first().innerText(), /1\. web chiama web[\s\S]*web\/checkout\.tsx:12 · diretto/);
  assert.ok(await selectable(steps.first().getByText('web/checkout.tsx:12', { exact: false })));
  // Bidirectional step <-> edge selection and openable proof (T2.D.9).
  const webToServer = canvas.getByRole('button', { name: 'web verso server, 1 import, In corso', exact: true });
  const serverToStripe = canvas.getByRole('button', { name: 'server verso card payment provider, 1 utilizzo, In corso', exact: true });
  const mapStep2 = steps.nth(1).getByRole('button', { name: /^2\. web chiama server/ });
  const mapStep5 = steps.nth(4).getByRole('button', { name: /^5\. server usa card payment provider/ });
  await mapStep2.click();
  await webToServer.and(page.locator('[aria-current="true"]')).waitFor({ state: 'attached' });
  assert.deepEqual([await current(mapStep2), await current(serverToStripe)], ['true', null]);
  await flowPanel.getByRole('button', { name: 'Prova del passo 2', exact: true }).click();
  await flowPanel.getByRole('region', { name: 'Prova del passo 2', exact: true }).getByText('web/api.ts:4', { exact: true }).waitFor();
  await serverToStripe.evaluate(el => el.focus());
  await page.keyboard.press('Enter');
  await mapStep5.and(page.locator('[aria-current="true"]')).waitFor();
  await serverToStripe.and(page.locator('[aria-current="true"]')).waitFor({ state: 'attached' });
  assert.ok(await flowPanel.isVisible());
  assert.deepEqual([await current(mapStep2), await current(serverToStripe)], [null, 'true']);
  await mapStep5.focus();
  await page.keyboard.press('Escape');
  await flowPanel.waitFor({ state: 'hidden' });
  assert.equal(await current(pay), 'page');
  // On the canvas its nodes have step numbers and its lines are a kind of their own.
  await thing('web, passi 1 e 2').waitFor();
  await thing('server, passi 2, 3, 4, 5, 6, 7 e 8').waitFor();
  await thing('card payment provider, passo 5').waitFor();
  await kindOfLine('Flusso seguito').waitFor();
  assert.match(await kindOfLine('Flusso seguito').innerText(), /Flusso seguito\s*4/);
  await panAway();
  await comes('web, passi 1 e 2', false);
  await pay.click();
  await flowPanel.waitFor();
  await comes('web, passi 1 e 2');
  await comes('card payment provider, passo 5');
  // Opening a group re-fetches /api/flow with open groups and keeps the prior layout visible while ELK lays out the new one.
  await page.evaluate(() => { window.holdLayout = true; window.heldLayout = null; });
  await opens('web').click();
  await page.waitForFunction(() => typeof window.heldLayout === 'function');
  await line('Dispongo il grafo…').waitFor();
  assert.deepEqual([await thing('web, passi 1 e 2').count(), await frame('web').count(), await busy.count()], [1, 0, 1]);
  await page.evaluate(() => { window.holdLayout = false; window.heldLayout(); });
  await line('Dispongo il grafo…').waitFor({ state: 'detached' });
  await frame('web').waitFor();
  await thing('checkout.tsx, passo 1').waitFor();
  await thing('api.ts, passi 1 e 2').waitFor();
  await closes('web').click();
  await thing('web, passi 1 e 2').waitFor();
  await row(/^nightlyReconcile\b.*\bincompleto\s*2\s*passi$/).click();
  await flowPanel.getByRole('heading', { name: 'nightlyReconcile', exact: true }).waitFor();
  assert.match(await flowPanel.getByRole('list', { name: 'Confini dei gruppi chiusi', exact: true }).innerText(), /entra in Pagamenti da a\.py · charge \(passo 1\)[\s\S]*esce da Pagamenti da b\.py · record \(passo 2\)/);
  await flowPanel.getByText(/da dimostrare: nessun arco dentro Pagamenti lega a\.py · charge a b\.py · record/).waitFor();
  await flowPanel.getByRole('list', { name: 'Dove si ferma la prova' }).getByText('call to refund is unresolved').waitFor();
  // Only a flow whose succession was read says what follows each step, and its proof says where.
  assert.match(await steps.nth(0).innerText(), /inizio[\s\S]*se the order is unpaid → passo 2/);
  assert.match(await steps.nth(1).innerText(), /fine del percorso/);
  await flowPanel.getByRole('button', { name: 'Prova del passo 1', exact: true }).click();
  const nextProof = flowPanel.getByRole('region', { name: 'Prova del passo 1', exact: true });
  await nextProof.getByText('Verso il passo 2', { exact: true }).waitFor();
  await nextProof.getByText('server/jobs.ts:7', { exact: true }).waitFor();
  const long = row(/^Flusso lungo\b.*\b4\s*3\s*passi$/);  // Count can space the animated digits in the accessible name.
  await long.click();
  await flowPanel.getByRole('heading', { name: 'Flusso lungo', exact: true }).waitFor();
  assert.equal(await steps.count(), 40);
  await flowPanel.getByRole('button', { name: 'Altri 3 passi' }).click();
  const others = flowPanel.getByRole('list', { name: 'Altri 3 passi' }).getByRole('listitem');
  await others.first().waitFor();
  assert.equal(await others.count(), 3);
  assert.match(await others.first().innerText(), /^41\. /);
  // Selecting an element in the sidebar opens its details over the flow.
  await row(/^web/).click();
  await details.getByRole('heading', { name: 'web', exact: true }).waitFor();
  await flowPanel.waitFor({ state: 'hidden' });
  assert.equal(await current(row(/^web/)), 'true');
  assert.equal(await elements.locator('[aria-current="true"]').count(), 1);
  assert.equal(await current(long), 'page');
  const listed = name => details.getByRole('list', { name, exact: true }).getByRole('listitem');
  assert.match(await details.innerText(), /Schermate del negozio[\s\S]*Tipo\s+componente\s+Posizione\s+interno[\s\S]*React[\s\S]*framework/);
  assert.equal(await listed('Relazioni visibili').count(), 3);
  assert.ok((await listed('Relazioni visibili').allInnerTexts()).includes('→ API gateway 1 utilizzo'));
  assert.equal(await listed('Evidenze').count(), 8);
  await details.getByRole('button', { name: '1 altra evidenza' }).click();
  await listed('1 altra evidenza').getByText('web/part8.tsx:9').waitFor();
  assert.match(await details.innerText(), /Lacune[\s\S]*shared_member/);
  // One live region, with the name alone, staying connected as selection changes.
  await page.evaluate(() => { window.liveRegion = document.querySelector('aside[aria-label="Dettaglio"] [aria-live="polite"]'); });
  await row(/^server/).click();
  await details.getByRole('heading', { name: 'server', exact: true }).waitFor();
  assert.deepEqual(await page.evaluate(() => [window.liveRegion.isConnected, window.liveRegion.textContent]), [true, 'server']);
  assert.equal(await details.locator('[aria-live]').count(), 1);
  assert.equal(await listed('Relazioni visibili').count(), 5);
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  assert.equal(await flowPanel.count(), 0);
  assert.equal(await current(long), 'page');
  await whole.click();
  await page.waitForFunction(() => document.querySelector('nav[aria-label="Mappa"] [aria-current="page"]').textContent === 'Tutta la mappa');
  await thing('web, contiene 3 elementi').waitFor();
  await kindOfLine('Flusso seguito').waitFor({ state: 'detached' });
  // What is chosen in the list is brought into view; when already in sight, view stays put.
  await panAway();
  await comes('card payment provider', false);
  await row(/^card payment provider/).click();
  await details.getByRole('heading', { name: 'card payment provider', exact: true }).waitFor();
  await canvas.getByRole('button', { name: 'card payment provider, esterno, servizio o API', exact: true }).waitFor();
  await comes('card payment provider');
  await rest();
  await canvas.getByRole('button', { name: 'Riduci', exact: true }).click();
  await rest();
  assert.ok(await inSight('card payment provider'));
  const seen = await viewAt('card payment provider');
  await row(/^card payment provider/).click();
  await frames(20);
  await rest();
  assert.deepEqual(await viewAt('card payment provider'), seen);
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  // Ctrl+F is the search of the view; a search that leaves nothing says so, with Azzera filtri.
  await page.keyboard.press('Control+f');
  assert.ok(await focused(search));
  await search.fill('zzzz');
  await main.getByText('Nessun elemento visibile.').waitFor();
  assert.equal(await canvas.count(), 0);
  await panel.getByText(/· 8 nascosti$/).waitFor();  // what the filters hide is counted beside the title
  assert.ok(await main.getByRole('button', { name: 'Azzera filtri', exact: true }).first().isEnabled());
  await main.getByRole('button', { name: 'Azzera filtri', exact: true }).last().click();
  await main.getByText('Nessun elemento visibile.').waitFor({ state: 'detached' });
  await thing('web').waitFor();
  assert.equal(await search.inputValue(), '');
  // F6 and Shift+F6 go from a region to the next.
  await nav.getByRole('button').first().focus();
  await page.keyboard.press('F6');
  assert.ok(await inMain());
  await page.keyboard.press('Shift+F6');
  assert.ok(await nav.evaluate(el => el.closest('aside').contains(document.activeElement)));
  // The rail is the person's choice, and from 620 to 850 the frame's.
  const smaller = page.getByRole('button', { name: 'Comprimi la barra laterale' });
  assert.ok((await smaller.boundingBox()).y < (await whole.boundingBox()).y);
  await smaller.click();
  await page.getByRole('button', { name: 'Espandi la barra laterale' }).waitFor();
  await page.waitForFunction(() => document.querySelector('nav[aria-label="Mappa"]').getBoundingClientRect().width < 100);
  assert.equal(await page.evaluate(() => localStorage.getItem('daodan.sidebar')), 'collapsed');
  assert.deepEqual([await whole.isVisible(), await elements.count()], [true, 0]);
  await page.getByRole('button', { name: 'Espandi la barra laterale' }).click();
  await page.waitForFunction(() => document.querySelector('nav[aria-label="Mappa"]').getBoundingClientRect().width > 200);
  // Light, dark and the system's theme, kept for both pages.
  await choose('Tema di sistema');
  await page.emulateMedia({ colorScheme: 'light' });
  await schemeIs(page, 'light');
  assert.equal(await kept(), 'system');
  await page.emulateMedia({ colorScheme: 'dark' });
  await schemeIs(page, 'dark');

  await page.setViewportSize({ width: 700, height: 820 });
  await page.waitForFunction(() => document.querySelector('nav[aria-label="Mappa"]').getBoundingClientRect().width < 100);
  assert.deepEqual([await whole.isVisible(), await row(/^pay/).isVisible(), await elements.count()], [true, true, 0]);
  assert.ok(await fits());
  const ranks = async () => {
    const [from, ...targets] = await Promise.all(['server', 'db/orders', 'queue/receipts'].map(name => thing(name).boundingBox()));
    if (!from || targets.some(box => !box)) return '';
    if (targets.every(to => to.x > from.x + from.width)) return 'right';
    if (targets.every(to => to.y > from.y + from.height)) return 'down';
    return '';
  };
  await thing('db/orders').waitFor();
  await until(async () => await ranks() === 'down', 'the ranks down');
  await page.setViewportSize({ width: 900, height: 820 });
  await until(async () => await ranks() === 'right', 'the ranks along');
  await rest();
  await infoButton.click();
  const overlay = page.getByRole('dialog', { name: 'Informazioni sul progetto' });
  await overlay.waitFor();
  await closeIn(overlay);
  await overlay.waitFor({ state: 'detached' });
  const sheet = page.getByRole('dialog', { name: 'Dettaglio' });
  await thing('server').waitFor();
  await busy.waitFor({ state: 'detached' });
  await thing('server').click();
  await sheet.waitFor();
  await closeIn(sheet);
  await sheet.waitFor({ state: 'detached' });
  await page.setViewportSize({ width: 390, height: 820 });
  const drawer = page.getByRole('dialog', { name: 'Mappa' });
  await page.getByRole('button', { name: 'Apri il menu' }).click();
  await drawer.getByRole('button', { name: /^web/ }).waitFor();
  await page.keyboard.press('Escape');
  await drawer.waitFor({ state: 'detached' });
  await page.getByRole('button', { name: 'Apri il menu' }).click();
  await drawer.getByRole('button', { name: /^web/ }).click();
  await drawer.waitFor({ state: 'detached' });
  await sheet.waitFor();
  await closeIn(sheet);
  await sheet.waitFor({ state: 'detached' });
  assert.ok((await canvas.boundingBox()).height >= 200);
  assert.ok(await fits());
  await page.setViewportSize({ width: wide, height: 850 });

  // Only a missing endpoint denotes an export. Discovery failures stay retryable.
  await context.route('**/api/runs', route => route.fulfill({ status: 500, json: { error: 'registro guasto' } }), { times: 1 });
  await page.reload();
  const discoveryFailure = main.getByRole('alert').filter({ hasText: 'registro guasto' });
  await discoveryFailure.waitFor();
  let runsBusy = 1;  // a busy project has runs all the same: its page does not fall back to standalone
  await context.route('**/api/runs', route => {
    runsBusy -= 1;
    return route.fulfill(runsBusy < 0 ? { json: { runs: [] } } : { status: 503, json: { error: 'project lock is held by another helper' } });
  });
  const asks = { refused: 'progetto occupato', held: null };
  await context.route('**/api/requests', async route => {
    if (asks.held) await asks.held.promise;
    return route.fulfill(asks.refused ? { status: 500, json: { error: asks.refused } } : { json: { requests: [] } });
  });
  let findingsBusy = 1;
  await context.route('**/api/findings', route => {
    findingsBusy -= 1;
    return route.fulfill(findingsBusy < 0 ? { json: { findings: [], gaps: [] } } : { status: 503, json: { error: 'project lock is held by another helper' } });
  });
  await discoveryFailure.getByRole('button', { name: 'Riprova' }).click();
  const noRuns = main.getByText('Creane uno qui sotto, o avvia una mappa nella sessione.');
  await page.getByText('Daodan è occupato, riprovo', { exact: true }).waitFor();
  await main.getByRole('progressbar', { name: 'Carico la mappa…' }).waitFor();
  await noRuns.waitFor();
  await line('Nessun run').waitFor();
  await nav.getByText('Nessuna mappa: non ci sono run.').waitFor();
  await page.keyboard.press('Control+f');
  await page.getByText('Questa vista non ha una ricerca.').waitFor();
  const session = main.getByRole('region', { name: 'Sessione e review', exact: true });
  await session.getByRole('progressbar', { name: 'Carico i finding…' }).waitFor();
  await session.getByText('Nessun finding: compaiono quando la sessione chiude una review.').waitFor();
  const listOf = name => session.getByRole('region', { name: new RegExp(`^${name}\\b`) });
  const unread = name => listOf(name).getByRole('alert');
  await unread('Richieste').waitFor();
  assert.match(await unread('Richieste').innerText(), /Errore[\s\S]*Richieste non lette[\s\S]*progetto occupato[\s\S]*Riprova/);
  Object.assign(asks, { refused: '', held: Promise.withResolvers() });
  await unread('Richieste').getByRole('button', { name: 'Riprova' }).click();
  await listOf('Richieste').getByRole('progressbar', { name: 'Carico le richieste…' }).waitFor();
  asks.held.resolve();
  await session.getByText('Nessuna richiesta.').waitFor();
  assert.ok((await session.boundingBox()).y > (await noRuns.boundingBox()).y);
  // Header controls stay in place when the run picker arrives.
  const controls = async () => {
    const places = [];
    for (const width of [1100, wide]) {
      await page.setViewportSize({ width, height: 850 });
      await infoButton.filter({ hasText: width < 1200 ? /^Informazioni$/ : /progetto$/ }).waitFor();
      const { x, y } = await infoButton.boundingBox();
      places.push(Math.round(x), Math.round(y));
    }
    return places;
  };
  const withNoRun = await controls();
  const server = { runs: [], posted: [], refuses: 'run già presente', held: Promise.withResolvers() };
  await context.route('**/api/runs', async route => {
    if (route.request().method() === 'GET') return route.fulfill({ json: { runs: server.runs } });
    server.posted.push(route.request().postDataJSON());
    await server.held.promise;
    return route.fulfill(server.refuses ? { status: 400, json: { error: server.refuses } } : { json: {} });
  });
  const said = text => session.getByRole('alert').filter({ hasText: text });
  const runName = session.getByRole('textbox', { name: 'Nome del run' });
  const create = session.getByRole('button', { name: 'Crea il run', exact: true });
  await create.click();
  await said('Scrivi il nome del run.').waitFor();
  assert.ok(await focused(runName));
  await runName.fill('Primo Run');
  await said('Scrivi il nome del run.').waitFor({ state: 'detached' });
  await create.click();
  await said('Solo minuscole, cifre e trattini').waitFor();
  assert.deepEqual(server.posted, []);
  await runName.fill('primo-run');
  await create.click();
  await create.and(page.locator('[aria-busy="true"]')).waitFor();
  await runName.press('Enter');
  server.held.resolve();
  await said('Richiesta non riuscita').waitFor();
  assert.match(await said('Richiesta non riuscita').innerText(), /Errore[\s\S]*Richiesta non riuscita[\s\S]*run già presente/);
  assert.deepEqual([server.posted, await runName.inputValue()], [[{ target: '.', run_id: 'primo-run' }], 'primo-run']);
  Object.assign(server, { refuses: '', runs: [{ run_id: 'primo-run', readable: true }] });
  await create.click();
  await line('shop · run primo-run').waitFor();
  assert.match(await main.getByRole('combobox', { name: 'Run' }).innerText(), /Run primo-run/);
  assert.deepEqual(await controls(), withNoRun);
  assert.equal(await session.count(), 0);
  await context.route('**/api/runs', route => route.fulfill({ json: { runs: [{ run_id: 'prima', readable: true }, { run_id: 'rotto', readable: false }, { run_id: 'demo', readable: true }] } }));
  await context.route('**/api/events?*', route => route.fulfill({ json: { events: [{ cursor: 1, timestamp: '10:00', event: 'phase_completed', message: 'fatto', phase: 2 }], next_cursor: 1, has_more: false } }));
  mode.exportBroken = true;  // a run in progress with unreadable view still displays live events
  await page.reload();
  await main.getByRole('alert').waitFor();
  await line('10:00 · Fase completata · fase 2 · fatto').waitFor();
  mode.exportBroken = false;
  const results = { refused: 'risultati occupati', held: Promise.withResolvers() };
  await context.route('**/api/findings', async route => {
    await results.held.promise;
    return route.fulfill(results.refused ? { status: 500, json: { error: results.refused } } : { json: {
      findings: [{ file: 'web/checkout.tsx', line: 12, severity: 'High', title: 'Premessa', request: 1 }, { severity: 'Low', title: 'Senza file', request: 1 }],
      gaps: ['lacuna della sessione'],
    } });
  });
  await page.reload();
  await line('10:00 · Fase completata · fase 2 · fatto').waitFor();
  const runPicker = main.getByRole('combobox', { name: 'Run' });
  assert.match(await runPicker.innerText(), /Run demo/);
  await runPicker.click();
  await page.getByRole('option', { name: 'Run prima', exact: true }).waitFor();
  assert.equal(await page.getByRole('option').count(), 2);
  const asked = page.waitForRequest(request => request.url().includes('/api/view?run=prima'));
  await page.getByRole('option', { name: 'Run prima', exact: true }).click();
  await asked;
  assert.match(await runPicker.innerText(), /Run prima/);
  await line('shop · run prima').waitFor();
  assert.equal(new URL(page.url()).searchParams.get('run'), 'prima');

  // The session and its review, behind their disclosure row.
  const requests = [];
  let polls = 0;
  page.on('request', request => { if (new URL(request.url()).pathname === '/api/findings') polls += 1; });
  const pendingRequest = Promise.withResolvers();
  await context.route('**/api/requests', async route => {
    if (route.request().method() === 'GET') return route.fulfill({ json: { requests } });
    if (server.refuses) return route.fulfill({ status: 400, json: { error: server.refuses } });
    await pendingRequest.promise;
    requests.push({ id: requests.length + 1, state: 'pending', ...route.request().postDataJSON() });
    return route.fulfill({ json: {} });
  });
  const sessionRow = main.getByRole('button', { name: 'Sessione e review', exact: true });
  await page.waitForTimeout(2500);
  assert.deepEqual([await sessionRow.getAttribute('aria-expanded'), await session.count(), polls], ['false', 0, 0]);
  await sessionRow.press('Enter');
  await session.getByText('Nessuna richiesta.').waitFor();
  assert.equal(await sessionRow.getAttribute('aria-expanded'), 'true');
  await listOf('Finding').getByRole('progressbar', { name: 'Carico i finding…' }).waitFor();
  await page.waitForTimeout(2500);
  assert.equal(polls, 1);
  results.held.resolve();
  await unread('Finding').waitFor();
  assert.match(await unread('Finding').innerText(), /Finding non letti[\s\S]*risultati occupati/);
  results.refused = '';
  await session.getByRole('heading', { name: 'Finding · 2', exact: true }).waitFor();
  const scope = session.getByRole('combobox', { name: 'Perimetro' });
  const send = session.getByRole('button', { name: 'Invia', exact: true });
  assert.match(await session.getByRole('combobox', { name: 'Cosa' }).innerText(), /Review/);
  assert.match(await scope.innerText(), /Changeset/);
  await session.getByRole('textbox', { name: 'Indicazioni' }).waitFor();
  await scope.click();
  await page.getByRole('option', { name: 'Funzionalità', exact: true }).click();
  const feature = session.getByRole('textbox', { name: 'Funzionalità' });
  await send.click();
  await said('Scrivi il nome della funzionalità.').waitFor();
  assert.deepEqual([requests, await focused(feature)], [[], true]);
  await feature.fill('Pagamenti');
  server.refuses = 'troppe richieste aperte';
  await send.click();
  await said('troppe richieste aperte').waitFor();
  assert.equal(await feature.inputValue(), 'Pagamenti');
  server.refuses = '';
  await send.click();
  await send.and(page.locator('[aria-busy="true"]')).waitFor();
  await feature.fill('Prossima domanda');
  pendingRequest.resolve();
  await session.getByRole('heading', { name: 'Richieste · 1', exact: true }).waitFor();
  assert.deepEqual(requests, [{ id: 1, state: 'pending', kind: 'review', scope: 'feature', text: 'Pagamenti' }]);
  assert.equal(await feature.inputValue(), 'Prossima domanda');
  const request = session.getByRole('list', { name: 'Richieste', exact: true }).getByRole('listitem');
  assert.match(await request.innerText(), /#1 Review · Funzionalità[\s\S]*in attesa della sessione[\s\S]*Pagamenti/);
  Object.assign(requests[0], { state: 'done', message: 'Un finding' });
  await request.filter({ hasText: 'Un finding' }).filter({ hasText: 'conclusa' }).waitFor();
  assert.deepEqual([await request.getByRole('button').count(), await selectable(request.getByText('Pagamenti'))], [0, true]);
  await session.getByText('Lacune · 1').waitFor();
  await session.getByText('lacuna della sessione').waitFor();
  assert.equal(await main.getByRole('alert').count(), 0);
  const findings = session.getByRole('list', { name: 'Finding', exact: true });
  const unplaced = findings.getByRole('listitem').filter({ hasText: 'Senza file' });
  assert.match(await unplaced.innerText(), /file non indicato[\s\S]*gravità bassa[\s\S]*Senza file/);
  assert.deepEqual([await unplaced.getByRole('button').count(), await selectable(unplaced.getByText('Senza file'))], [0, true]);
  const finding = findings.getByRole('button', { name: /gravità alta/ });
  assert.match(await finding.innerText(), /web\/checkout\.tsx:12[\s\S]*Premessa[\s\S]*gravità alta/);
  // Clicking a finding brings the visible node that holds the file into view and selects it.
  await row(/^card payment provider/).click();
  await details.getByRole('heading', { name: 'card payment provider', exact: true }).waitFor();
  await panAway();
  await comes('web', false);
  await finding.click();
  await details.getByRole('heading', { name: 'web', exact: true }).waitFor();
  await comes('web');
  await thing('web').and(page.locator('[aria-current="true"]')).waitFor();
  // One solid button in the page while the session form is open: «Apri sul posto» in the inspector.
  const openBtn = details.getByRole('button', { name: 'Apri web', exact: true });
  const fill = await openBtn.evaluate(el => getComputedStyle(el).backgroundColor);
  const solid = (buttons, color) => buttons.filter(el => getComputedStyle(el).backgroundColor === color).map(el => el.getAttribute('aria-label') ?? el.textContent);
  assert.deepEqual(await page.getByRole('button').evaluateAll(solid, fill), ['Apri web']);
  await openBtn.click();
  await frame('web').waitFor();
  await finding.click();
  await details.getByRole('heading', { name: 'checkout.tsx', exact: true }).waitFor();
  await closeIn(details);
  await details.waitFor({ state: 'hidden' });
  await row('Chiudi web').click();  // the session can leave the frame's arrow under the zoom controls
  await frame('web').waitFor({ state: 'detached' });
  await sessionRow.press('Enter');
  await session.waitFor({ state: 'detached' });
  const pollsAtClose = polls;
  await page.waitForTimeout(2500);
  assert.equal(polls, pollsAtClose);

  await context.route('**/api/runs', route => route.fulfill({
    json: { runs: [{ run_id: 'file-opened', readable: true }], session: false },
  }), { times: 1 });
  await page.reload();
  await line('shop · run file-opened').waitFor();
  assert.equal(await sessionRow.count(), 0);

  // Confirm /data/visual.json was never requested across the whole map workflow.
  assert.deepEqual(visualJsonRequests, []);

  // The theme the person picks on one page is followed live by the other one (the storage event).
  await choose('Tema chiaro');
  await schemeIs(page, 'light');
  const tab = await context.newPage(), app = await context.newPage();
  const withToken = tab.waitForRequest(request => request.url().endsWith('/api/mark?id=stripe&token=prova'));
  await tab.goto('http://daodan.test/?token=prova');
  await withToken;
  await schemeIs(tab, 'light');
  await app.goto('http://daodan.test/app/?token=test');
  await schemeIs(app, 'light');
  await page.bringToFront();
  await choose('Tema scuro');
  await schemeIs(tab, 'dark');
  await schemeIs(app, 'dark');
  await app.bringToFront();
  await app.keyboard.press('Control+k');
  await app.getByRole('dialog', { name: 'Digita un comando' }).getByRole('option', { name: 'Tema chiaro' }).click();
  await schemeIs(page, 'light');
  await tab.close();
  await app.close();
  // In a browser the map opens in a tab of its own, with no way back; in a window the two pages take each other's place.
  const says = "Torna all'analisi";
  await page.goto('http://daodan.test/app/?token=test');
  await page.getByRole('navigation', { name: 'Viste' }).getByRole('button', { name: /^Grafo/ }).click();
  const [popup] = await Promise.all([page.waitForEvent('popup'), page.getByRole('link', { name: 'Apri l’esploratore', exact: true }).click()]);
  await popup.getByRole('main', { name: 'Mappa', exact: true }).waitFor();
  assert.deepEqual([new URL(page.url()).pathname, popup.url(), await popup.getByRole('button', { name: says }).count()], ['/app/', 'http://daodan.test/?token=test&run=demo', 0]);
  await popup.keyboard.press('Control+k');
  await popup.getByRole('option', { name: 'Informazioni sul progetto' }).waitFor();
  assert.equal(await popup.getByRole('option', { name: says }).count(), 0);
  await popup.close();
  // In a window of its own, what asks and an analysis that ends are said on the desktop too, until the person turns it off.
  {
    quiet();
    const win = await opened(browser, { width: 1280, own: true });
    await win.goto('http://daodan.test/app/?token=test');
    await win.waitForFunction(() => window.setServerState);
    const asks = host => win.evaluate(one => window.setServerState({ egress: [{ tool: 'gradle', project: '/p', requests: [{ host: one, port: 443, address: null, network: false, declared_in: [] }] }] }), host);
    const onDesktop = () => win.evaluate(() => window.calls.filter(([command]) => command === 'plugin:sigrid|notice').map(([, args]) => args));
    const drawer = win.getByRole('complementary', { name: 'Richieste', exact: true });
    await win.getByRole('status').filter({ hasText: 'Contesto pronto' }).waitFor();
    assert.deepEqual(await onDesktop(), []);  // never on a run that is already over when the window opens
    await asks('repo.example.com');
    await drawer.waitFor();
    await win.waitForFunction(() => window.calls.some(([command]) => command === 'plugin:sigrid|notice'));
    assert.deepEqual(await onDesktop(), [{ key: '1', title: '1 richiesta aspetta la tua risposta.', text: 'Apri Daodan per rispondere.' }]);
    await win.evaluate(running => window.setServerState({ run: { pass: { state: 'running' }, plan: running } }), plan);
    await win.getByRole('status').filter({ hasText: 'Analisi in corso' }).waitFor();
    await win.evaluate(() => window.setServerState({}));
    await win.getByRole('status').filter({ hasText: 'Contesto pronto' }).waitFor();
    await win.waitForFunction(() => window.calls.filter(([command]) => command === 'plugin:sigrid|notice').length === 2);
    assert.deepEqual((await onDesktop())[1], { key: '2', title: 'Analisi completata con avvisi sulle dipendenze.', text: 'demo/shop · main — Apri Daodan per vedere i risultati.' });
    await drawer.getByRole('switch', { name: 'Notifiche di Windows', exact: true }).focus();
    await win.keyboard.press('Space');
    await asks('other.example.com');
    await drawer.getByText('other.example.com:443', { exact: true }).waitFor();
    await win.evaluate(running => window.setServerState({ run: { pass: { state: 'running' }, plan: running } }), plan);
    await win.getByRole('status').filter({ hasText: 'Analisi in corso' }).waitFor();
    await win.evaluate(() => window.setServerState({}));
    await win.getByRole('status').filter({ hasText: 'Contesto pronto' }).waitFor();
    await win.waitForTimeout(200);
    assert.equal((await onDesktop()).length, 2);
    await win.context().close();
  }
  {
    quiet();
    const win = await opened(browser, { width: 1280, own: true });
    const told = () => win.evaluate(() => window.calls.filter(([command]) => command === 'plugin:sigrid|chrome').map(([, args]) => args.title));
    const until = async (holds, what) => { for (const end = Date.now() + 8000; !await holds(); await win.waitForTimeout(50)) assert.ok(Date.now() < end, what); };
    const buttons = () => win.locator('[data-slot="window-controls"]').getByRole('button').evaluateAll(all => all.map(el => el.getAttribute('aria-label')));
    const bar = win.getByRole('toolbar', { name: 'Daodan', exact: true });
    const toMap = async () => {
      const link = win.getByRole('link', { name: 'Apri l’esploratore', exact: true });
      assert.equal(await link.getAttribute('target'), null);
      await link.click();
      await win.getByRole('main', { name: 'Mappa', exact: true }).waitFor();
      assert.equal(win.url(), 'http://daodan.test/?token=test&run=demo');
    };
    const onGraph = async () => {
      await win.waitForURL('http://daodan.test/app/?token=test');
      await win.getByRole('main', { name: 'Grafo', exact: true }).waitFor();  // the screen it was left on
    };
    await win.goto('http://daodan.test/app/?token=test');
    const places = win.getByRole('navigation', { name: 'Viste' });
    await places.getByRole('button', { name: /^Analisi/ }).waitFor();
    assert.deepEqual(await buttons(), ['Riduci a icona', 'Ingrandisci', 'Chiudi']);
    await until(async () => (await told()).at(-1) === 'Daodan · Analisi', 'the title of the App');
    await places.getByRole('button', { name: /^Grafo/ }).click();
    await toMap();
    assert.deepEqual(await buttons(), ['Riduci a icona', 'Ingrandisci', 'Chiudi']);
    await until(async () => (await told()).at(-1) === 'Daodan · Mappa', 'the title of the map');
    await bar.getByRole('button', { name: says, exact: true }).click();
    await onGraph();
    await toMap();
    await win.keyboard.press('Control+k');
    await win.getByRole('dialog', { name: 'Digita un comando' }).getByRole('option', { name: says }).click();
    await onGraph();
    // The synthesis has the link too.
    await win.evaluate(() => localStorage.setItem('daodan-app-v3', JSON.stringify({ ...JSON.parse(localStorage.getItem('daodan-app-v3')), screen: 'analysis', analysisStage: 'assemble_graph' })));
    await win.reload();
    await win.getByRole('region', { name: '8. Grafo finale', exact: true }).waitFor();
    await toMap();
    assert.equal(win.context().pages().length, 1);
    await win.context().close();
  }

  assert.deepEqual(errors, []);
  console.log('Passed the App (frame, palette, steps, repository, graph, server, theme) and the map (frame, palette, canvas, groups in place, moves, motion, logos, places and things, details, filters, runs, theme).');
} finally { await browser.close(); }
