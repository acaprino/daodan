import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { part } from './cases.mjs';
import { Stop } from './outcome.mjs';

const key = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const defaultRoot = path.join(import.meta.dirname, '../app');
const embeddedDir = path.resolve(import.meta.dirname, '../..');
const files = (folder) => fs.readdirSync(folder, { withFileTypes: true })
  .filter(entry => entry.isFile()).map(entry => entry.name).sort();
const digest = data => createHash('sha256').update(data).digest('hex');

/** True when this engine copy lives inside a project's qa/auat/engine/ folder (../app.mjs exists). */
export const isEmbedded = () => fs.existsSync(path.join(embeddedDir, 'app.mjs'));
export const slugOf = (folder) => path.basename(folder).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'app';

/** Splits selected cases by unit for CI matrix runners (one machine per unit). */
export const units = ({ cases, mobile, real }) => Object.entries(Object.groupBy(cases, one => one.unit))
  .map(([unit, list]) => ({
    unit,
    cases: [...(real ? ['live'] : []), ...(mobile ? ['mobile'] : []), ...list.map(one => one.id.toLowerCase())].join(' '),
  }));

/** The deployed test copy, as it is now: what the machine finds later must be the same. */
async function deployed({ url, hosts = [] }) {
  if (!/^https:\/\/[a-z0-9.-]+\/$/.test(url ?? '')) throw new Stop('INVALID_URL');
  const page = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(60_000) }).catch(() => null);
  if (!page?.ok) throw new Stop('TEST_COPY_UNREACHABLE');
  return { url, hosts, sha256: digest(Buffer.from(await page.arrayBuffer())) };
}

function project(dir, app) {
  if (app.type !== 'web') return {};
  const local = path.join(dir, 'materials');
  if (fs.existsSync(local)) return {
    preview: path.join(local, 'preview'), photos: path.join(local, 'photos'),
    manifest: JSON.parse(fs.readFileSync(path.join(local, 'candidate.json'), 'utf8')),
  };
  const config = path.resolve(dir, app.project);
  if (!fs.existsSync(config)) throw new Stop('PROJECT_NOT_FOUND');
  const data = JSON.parse(fs.readFileSync(config, 'utf8'));
  const resolve = name => path.resolve(path.dirname(config), name);
  return {
    preview: resolve(data.preview), playbook: data.playbook && resolve(data.playbook),
    photos: data.photos && resolve(data.photos), allowedPhotos: data.allowedPhotos ?? {},
  };
}

export async function playbook(name, args, inventory = false, root = defaultRoot, projectRoot = process.env.AUAT_PROJECT) {
  // VM discovery in a newly stamped project must work before the CI runner is installed.
  const { feature, select } = await import('./gherkin.mjs');
  const { mouse, press, windows } = await import('./windows.mjs');
  const { until } = await import('./session.mjs');
  const embedded = root === defaultRoot && isEmbedded();
  let dir;
  if (embedded) {
    dir = embeddedDir;
  } else {
    if (!name || !key.test(name)) throw new Stop('UNKNOWN_APP');
    // A kit is self-contained and brings its own app/. Here there is none: the cases live in the repository of their project.
    const bundled = path.join(root, name);
    dir = fs.existsSync(path.join(bundled, 'app.mjs')) ? bundled
      : path.resolve(projectRoot || path.resolve(root, '../..', name), 'qa/auat');
  }
  if (!fs.existsSync(path.join(dir, 'app.mjs'))) throw new Stop('UNKNOWN_APP');
  const load = async file => (await import(pathToFileURL(path.join(dir, file)))).default;
  const app = await load('app.mjs');
  const appName = name || app.id || slugOf(path.resolve(dir, '../..'));
  if (!key.test(appName)) throw new Stop('UNKNOWN_APP');
  // Accept steps.mjs first, falling back to legacy passi.mjs for existing sibling projects.
  const stepsFile = ['steps.mjs', 'passi.mjs'].find(file => fs.existsSync(path.join(dir, file)));
  if (!stepsFile) throw new Stop('STEPS_MISSING');
  const definitions = await load(stepsFile);
  const actions = typeof definitions === 'function' ? definitions({ Stop, until, windows, press, mouse }) : definitions;
  if (!Array.isArray(actions)) throw new Stop('INVALID_DEFINITION');
  const source = project(dir, app);
  const books = new Map();
  const catalog = [];
  for (const folder of [path.join(dir, 'playbook'), source.playbook].filter(Boolean)) {
    if (!fs.existsSync(folder)) throw new Stop('PLAYBOOK_MISSING');
    for (const file of files(folder).filter(name => name.endsWith('.feature'))) {
      const unit = path.basename(file, '.feature');
      if (!key.test(unit) || ['mobile', 'connected', 'collegati'].includes(unit) || books.has(unit)) throw new Stop('INVALID_UNIT');
      const text = fs.readFileSync(path.join(folder, file), 'utf8');
      books.set(unit, text);
      catalog.push(...feature(unit, text, actions));
    }
  }
  if (!catalog.length) throw new Stop('EMPTY_PLAYBOOK');
  // The kit combines both source folders into one.
  if (source.playbook) catalog.sort((a, b) => a.unit < b.unit ? -1 : a.unit > b.unit ? 1 : 0);
  if (inventory) return { ...part(appName, catalog), name: appName, app, dir };
  const wanted = [...args];
  const prefix = (...words) => app.type === 'web' && words.includes(wanted[0]) && Boolean(wanted.shift());
  const real = prefix('live', 'dal-vero'), mobile = prefix('mobile');
  if (real) source.live = await deployed(app.live ?? {});
  const cases = select(catalog, wanted.length ? wanted : app.defaults ?? []);
  // The invented data of the preview are not there: a case runs live only when its steps are ready for it.
  if (real && cases.some(c => !app.live.cases?.includes(c.base))) throw new Stop('PREVIEW_ONLY_CASE');
  return { name: appName, app, dir, books, source, cases, mobile, real };
}

// Enumerate only public static assets. No repository, dotfiles, source maps or browser profile.
function assets(folder, prefix = '') {
  const result = [];
  for (const item of fs.readdirSync(path.join(folder, prefix), { withFileTypes: true })) {
    if (item.name.startsWith('.')) continue;
    const file = prefix + item.name;
    if (item.isDirectory()) result.push(...assets(folder, file + '/'));
    else if (item.isFile() && /\.(?:css|html|js|mjs|png|jpe?g|webp|svg|ico|woff2?|ttf|webmanifest)$/i.test(file)) result.push(file);
  }
  return result.sort();
}

/** A machine may run one unit of its kit: what it runs is byte for byte what was packed. */
const within = (one, all) => one.sha256 === all.sha256 && one.url === all.url && one.mobile === all.mobile && one.cases.every(id => all.cases.includes(id))
  && ['photos', 'features'].every(kind => Object.entries(one[kind]).every(([name, hash]) => all[kind][name] === hash));

export function candidate({ app, source, cases, mobile, books }, destination) {
  const hash = createHash('sha256');
  const photos = {};
  const copy = (relative, bytes) => {
    if (!destination) return;
    const target = path.join(destination, relative);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, bytes, { flag: 'wx' });
  };
  const { live } = source;
  const publicFiles = !live && fs.existsSync(source.preview) ? assets(source.preview) : [];
  if (!live && !publicFiles.includes('index.html')) throw new Stop('PREVIEW_MISSING');
  for (const file of publicFiles) {
    const bytes = fs.readFileSync(path.join(source.preview, file));
    hash.update(JSON.stringify([file, digest(bytes)]));
    copy('preview/' + file, bytes);
  }
  const required = new Set(cases.flatMap(c => c.texts.flatMap(text =>
    text.match(/\b[\w-]+\.(?:jpe?g|webp|png)\b/gi) ?? [])));
  for (const c of cases) for (const file of app.fixtures?.[c.base] ?? []) required.add(file);
  for (const file of required) {
    const allowed = source.manifest?.photos ?? source.allowedPhotos;
    if (!source.photos || !Object.hasOwn(allowed, file) || !files(source.photos).includes(file)) throw new Stop('PHOTO_NOT_ALLOWED');
    const bytes = fs.readFileSync(path.join(source.photos, file));
    if (digest(bytes) !== allowed[file]) throw new Stop('PHOTO_CHANGED');
    photos[file] = allowed[file];
    copy('photos/' + file, bytes);
  }
  const features = Object.fromEntries([...new Set(cases.map(c => c.unit))].map(unit => [unit, digest(books.get(unit))]));
  const manifest = { ...(live && { url: live.url }), sha256: live?.sha256 ?? hash.digest('hex'), mobile, photos, features, cases: cases.map(c => c.id) };
  if (source.manifest && !within(manifest, source.manifest)) throw new Stop('CANDIDATE_CHANGED');
  copy('candidate.json', JSON.stringify(manifest, null, 2));
  return manifest;
}

// The destination is a new directory inside the transport's temporary folder.
export function stage(destination, plan) {
  const { name, dir, books, cases, app } = plan;
  const base = path.join(destination, 'app');
  fs.mkdirSync(base);
  const target = path.join(base, name);
  fs.mkdirSync(target);
  fs.mkdirSync(path.join(target, 'playbook'));
  // Copy both parts/ and legacy parti/ so existing sibling projects keep working.
  for (const sub of ['', 'parts', 'parti']) {
    const folder = path.join(dir, sub);
    if (!fs.existsSync(folder)) continue;
    if (sub) fs.mkdirSync(path.join(target, sub));
    for (const file of files(folder).filter(file => file.endsWith('.mjs') && !file.endsWith('.test.mjs'))) {
      fs.copyFileSync(path.join(folder, file), path.join(target, sub, file));
    }
  }
  for (const unit of new Set(cases.map(c => c.unit))) {
    fs.writeFileSync(path.join(target, 'playbook', unit + '.feature'), books.get(unit));
  }
  if (app.type === 'web') candidate(plan, path.join(target, 'materials'));
}
