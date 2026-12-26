// Daodan's script for `nextjs.py`, run in Daodan's container, in the folder of a Next.js project whose packages are restored, with
// no argument. It asks the `next` the project installed (resolved from the working folder, not from this script's) for its pages
// and route handlers, through the functions `next build` itself lists them with before it compiles: `loadConfig`, `findPagesDir`,
// `createValidFileMatcher`, `recursiveReadDir`, `createPagesMapping`, `normalizeAppPath`. No rule on a file name is written here.
// They are not a documented interface. They are read, function by function, in the published packages from 14.0.4 to 16.5.3
// (docs/upstream-gaps.md, «Next.js»); where one is missing the script stops with exit 4 and `next typegen` is still read.
// The last line of the standard output (the config may print before it) is always one JSON object with what is known so far:
// `{node, version, package, routes}`: the Node.js that runs, the version of the `next` it loaded and its `package.json`, and each
// route `{shape, path, file, beside}`: the config type of `next typegen` for that kind of file, the public path, the file relative
// to the working folder, and whether Next.js shows the page beside another of the same address (a slot, an intercepted route).
// A metadata file (`sitemap.ts`, `icon.png`) is left out, as `next typegen` leaves it out.
// Exit 3: the project has no `next`. Exit 4: this `next` lacks one of the functions, or has it with other arguments. Exit 5: `loadConfig` failed (the config throws).
// Exit 6: Next.js refused the folders (no `app` or `pages`). The cause, its first line, is the standard error.
// shortcut: `basePath` is told, not added to the paths; add it when a reader joins them to an address of the running app.
import path from 'node:path';
import { createRequire } from 'node:module';

const folder = process.cwd();
const require = createRequire(`${folder}/`);
const answer = { node: process.versions.node };
const end = (code) => process.stdout.write(`${JSON.stringify(answer)}\n`, () => process.exit(code));
const first = (error) => String(error?.message ?? error).split('\n')[0]; // whole: a cut here would hide a secret from the check that reads it

class Stop extends Error {
  constructor(message, code) {
    super(message);
    this.code = code;
  }
}

// The first of `modules` of Next.js that has every one of `names`: a module that moved between versions has more than one place.
function next(names, ...modules) {
  for (const module of modules) {
    let file;
    try {
      file = require.resolve(`next/dist/${module}`);
    } catch {
      continue; // not in this version
    }
    const found = require(file);
    if (names.every((name) => found[name] !== undefined)) return Object.fromEntries(names.map((name) => [name, found[name]]));
  }
  throw new Error(`next ${answer.version} has no ${names.join(', ')} in ${modules.join(' or ')}`);
}

// What this Next.js lists its pages with; a module that does not load says so, as one that is not there.
function functions() {
  const found = {
    ...next(['PHASE_PRODUCTION_BUILD', 'BLOCKED_PAGES'], 'shared/lib/constants'),
    ...next(['PAGES_DIR_ALIAS', 'APP_DIR_ALIAS'], 'lib/constants'),
    loadConfig: next(['default'], 'server/config').default,
    ...next(['findPagesDir'], 'lib/find-pages-dir'),
    ...next(['createValidFileMatcher'], 'server/lib/find-page-file'),
    ...next(['recursiveReadDir'], 'lib/recursive-readdir'),
    ...next(['createPagesMapping'], 'build/route-discovery', 'build/entries'),
    ...next(['normalizeAppPath'], 'shared/lib/router/utils/app-paths'),
    ...next(['isAppRouteRoute'], 'lib/is-app-route-route'),
    ...next(['isAPIRoute'], 'lib/is-api-route'),
    ...next(['isInterceptionRouteAppPath', 'extractInterceptionRouteInformation'],
      'shared/lib/router/utils/interception-routes', 'server/lib/interception-routes', 'server/future/helpers/interception-routes'),
  };
  // Up to 13.4 it takes a second argument, and `recursiveReadDir` takes others too.
  if (found.findPagesDir.length !== 1) throw new Error(`next ${answer.version} has a findPagesDir with other arguments`);
  return found;
}

async function list() {
  try {
    const manifest = require.resolve('next/package.json');
    answer.version = require(manifest).version;
    answer.package = path.relative(folder, manifest);
  } catch (error) {
    throw new Stop(`next is not installed for ${folder}: ${first(error)}`, 3);
  }
  let from;
  try {
    from = functions();
  } catch (error) {
    throw new Stop(first(error), 4);
  }
  let config;
  try {
    config = await from.loadConfig(from.PHASE_PRODUCTION_BUILD, folder);
  } catch (error) {
    throw new Stop(`loadConfig failed: ${first(error)}`, 5);
  }
  if (config.basePath) answer.basePath = config.basePath;
  const { pagesDir, appDir } = from.findPagesDir(folder);
  const { pageExtensions } = config;
  const matcher = from.createValidFileMatcher(pageExtensions, appDir);

  // The files of a router as Next.js finds them, each under the page name it gives it; its own built-in pages are no file of the project.
  async function pages(pagesType, root, alias, options) {
    const pagePaths = await from.recursiveReadDir(root, options);
    const mapped = await from.createPagesMapping({ isDev: false, pageExtensions, pagesType, pagePaths, pagesDir, appDir, appDirOnly: false });
    return Object.entries(mapped).filter(([, file]) => file.startsWith(`${alias}/`))
      .map(([page, file]) => [page, path.relative(folder, path.join(root, file.slice(alias.length)))]);
  }
  const routes = [];
  if (pagesDir) {
    for (const [page, file] of await pages('pages', pagesDir, from.PAGES_DIR_ALIAS, { pathnameFilter: matcher.isPageFile })) {
      if (from.BLOCKED_PAGES.includes(page)) continue; // `_app`, `_document`, `_error`: no address reaches them
      routes.push({ shape: from.isAPIRoute(page) ? 'ApiRouteConfig' : 'PagesPageConfig', path: page, file, beside: false });
    }
  }
  if (appDir) {
    const options = {
      pathnameFilter: (file) => matcher.isAppRouterPage(file) && !matcher.isMetadataFile(file),
      ignorePartFilter: (part) => part.startsWith('_'), // a private folder, as `next build` passes it
    };
    for (const [page, file] of await pages('app', appDir, from.APP_DIR_ALIAS, options)) {
      const route = from.normalizeAppPath(page);
      const intercepts = from.isInterceptionRouteAppPath(route);
      routes.push({
        shape: from.isAppRouteRoute(page) ? 'RouteHandlerConfig' : 'AppPageConfig',
        path: intercepts ? from.extractInterceptionRouteInformation(route).interceptedRoute : route,
        file,
        beside: intercepts || page.split('/').some((part) => part.startsWith('@')),
      });
    }
  }
  answer.routes = routes;
}

list().then(() => end(0), (error) => {
  process.stderr.write(`daodan-next: ${first(error)}\n`);
  end(error instanceof Stop ? error.code : 6);
});
