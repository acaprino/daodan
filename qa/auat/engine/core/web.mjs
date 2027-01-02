// A static release, seen by the browser at one invented address with no HTTP server; or, in "live" mode, the deployed test copy
// of an app, with its own servers. Never a real profile.
import fs from 'node:fs';
import path from 'node:path';
import { chromium, devices } from 'playwright-core';
import { alive } from './cases.mjs';
import { codeOf, Stop } from './outcome.mjs';

const baseURL = 'https://auat.invalid/';

// Inspect each component before descending: a Windows junction can lead outside the release.
function file(root, name) {
  let current = root;
  for (const part of name.split('/')) {
    if (!part || part.startsWith('.') || /[\\:\x00-\x1f]|[. ]$/.test(part)) throw new Stop('INVALID_PATH');
    current = path.join(current, part);
    const info = fs.lstatSync(current, { throwIfNoEntry: false });
    if (!info) return null;
    if (info.isSymbolicLink()) throw new Stop('INVALID_PATH');
  }
  const real = fs.realpathSync.native(current);
  if (path.relative(current, real)) throw new Stop('INVALID_PATH');
  return fs.statSync(real).isFile() ? real : null;
}

function directory(folder) {
  if (!folder || !fs.lstatSync(folder).isDirectory()) throw new Stop('INVALID_PATH');
  return fs.realpathSync.native(folder);
}

function release(folder) {
  let root;
  try {
    root = directory(folder);
    if (!file(root, 'index.html')) throw new Stop('INVALID_WEB_BUILD');
  } catch { throw new Stop('INVALID_WEB_BUILD'); }

  return (route) => {
    const request = route.request();
    if (request.method() !== 'GET' || !request.url().startsWith(baseURL)) return route.abort('blockedbyclient');
    let asset;
    try {
      const name = decodeURIComponent(new URL(request.url()).pathname.slice(1)).replace(/\/$/, '');
      asset = file(root, name || 'index.html');
      if (!asset && request.isNavigationRequest()) asset = file(root, 'index.html');
    } catch { return route.abort('blockedbyclient'); }
    return asset ? route.fulfill({ path: asset }) : route.fulfill({ status: 404 });
  };
}

/** `live`: only the test copy and the hosts its project names, over HTTPS. */
const only = ({ url, hosts }) => {
  const allowed = new Set([new URL(url).host, ...hosts]);
  return (route) => {
    const { protocol, host } = new URL(route.request().url());
    return protocol === 'https:' && allowed.has(host) ? route.continue() : route.abort('blockedbyclient');
  };
};

/** Who this machine is, signed by GitHub: the test copy checks it before it grants an account. No key is kept anywhere. */
async function identity(audience) {
  const { ACTIONS_ID_TOKEN_REQUEST_URL: url, ACTIONS_ID_TOKEN_REQUEST_TOKEN: token } = process.env;
  if (!url || !token) throw new Stop('BLOCKED_REQUIRES_GITHUB');
  const answer = await fetch(`${url}&audience=${encodeURIComponent(audience)}`, { headers: { authorization: `Bearer ${token}` } });
  if (!answer.ok) throw new Stop('IDENTITY_NOT_OBTAINED');
  return (await answer.json()).value;
}

async function launch(live) {
  // Keep even requests Chromium handles outside Playwright's routing off the network.
  const args = live ? [] : ['--proxy-server=http://auat.invalid:9', '--proxy-bypass-list=<-loopback>',
    '--host-resolver-rules=MAP * ~NOTFOUND', '--force-webrtc-ip-handling-policy=disable_non_proxied_udp'];
  if (process.platform === 'win32') {
    try { return await chromium.launch({ channel: 'msedge', args }); }
    catch { /* Windows without Edge can use Playwright's Chromium. */ }
  }
  try { return await chromium.launch({ args }); }
  catch { throw new Stop('BROWSER_UNAVAILABLE'); }
}

/** Call start before each attempt. The case may install its fixtures before its first page.goto('/'). */
export async function browser({ folder, live, photos, mobile, recording }) {
  const serve = live ? only(live) : release(folder);
  const instance = await launch(live);
  let context, page;
  const undo = [];

  async function revive() {
    if (!context) return;
    try { await recording?.stop(); }
    finally {
      await context.close();
      context = page = null;
      for (const back of undo.splice(0)) await back().catch((error) => console.log(`CLEANUP\t${codeOf(error)}`));
    }
  }

  return {
    browser: `${instance.browserType().name()} ${instance.version()}`,
    live: Boolean(live),
    url: live?.url ?? baseURL,
    identity,
    /** What an attempt leaves outside the browser, such as an account: `back` removes it when the attempt is over. */
    after(back) { undo.push(back); },
    get page() { alive(); return page; },
    photo(name) {
      alive();
      if (typeof name !== 'string' || !/^[a-z0-9][a-z0-9._ -]*\.(?:jpe?g|png|webp)$/i.test(name)) throw new Stop('INVALID_PHOTO');
      try {
        const found = file(directory(photos), name);
        if (found) return found;
      } catch { throw new Stop('INVALID_PHOTO'); }
      throw new Stop('PHOTO_MISSING');
    },
    async start() {
      alive();
      await revive();
      try {
        // Keep it-IT default locale for existing Italian web apps under test.
        context = await instance.newContext({
          ...(mobile && devices['Pixel 7']), baseURL: live?.url ?? baseURL, locale: 'it-IT', serviceWorkers: 'block',
        });
        await context.route(/.*/, serve);
        await context.routeWebSocket(/.*/, (socket) => socket.close({ code: 1008 }));
        page = await context.newPage();
        await recording?.start(page);
      } catch {
        await revive();
        throw new Stop('WEB_START_FAILED');
      }
    },
    revive,
    async quit() {
      try { await revive(); }
      finally { await instance.close(); }
    },
  };
}
