'use strict';
// Robot Shop. Use the actual servers, the application's Redis client and its seeded database.
const app = require('./app.cjs');
const { pressJournal } = require('./explore.cjs');
const loginWall = require('./login_wall.cjs');
const redis = require('/work/cart/node_modules/redis');
const assert = require('node:assert/strict');
const { setTimeout: delay } = require('node:timers/promises');
const { promisify } = require('node:util');
const origin = 'http://127.0.0.1:8090';

async function product(page) {
  const cdn = 'https://ajax.googleapis.com/ajax/libs/angularjs/1.6.7/';
  for (const file of ['angular.js', 'angular-route.js']) {
    await page.route(cdn + file, route => route.fulfill({ path: __dirname + '/' + file }));
  }
  await page.route('https://fonts.googleapis.com/**', route => route.abort());
  await page.goto(origin + '/');
  await page.unrouteAll();
  await page.getByText('Robot', { exact: true }).click();
  const [response] = await Promise.all([
    page.waitForResponse(origin + '/api/catalogue/product/STAN-1'),
    page.locator('a[href="product/STAN-1"]').click(),
  ]);
  assert.equal((await response.json()).price, 67);
  assert.equal(page.url(), origin + '/product/STAN-1');
  await page.waitForLoadState('networkidle');
  assert.equal((await page.locator('.carttotal').innerText()).trim(), 'Empty');
  const cart = (await page.locator('.footer').innerText()).trim();
  assert.match(cart, /^anonymous-\d+$/);
  return cart;
}

// Let both handlers run before Redis resumes. Separate only delivery of the two answers
// so the same visible message can be counted twice, even if the responses arrive reversed.
async function separateAnswers(page, path) {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp.send('Fetch.enable', { patterns: [{ urlPattern: origin + path, requestStage: 'Response' }] });
  let first = true;
  const second = new Promise(resolve => {
    cdp.on('Fetch.requestPaused', ({ requestId }) => {
      if (first) {
        first = false;
        void cdp.send('Fetch.continueRequest', { requestId });
      } else resolve(requestId);
    });
  });
  return async () => cdp.send('Fetch.continueRequest', { requestId: await second });
}

async function trial(page, service, control, record) {
  page.setDefaultTimeout(15000);
  const cart = await product(page);
  const path = '/api/cart/add/' + cart + '/STAN-1/1';
  const press = pressJournal(origin)(page, loginWall.observe(page, origin));
  const client = redis.createClient(), monitor = redis.createClient();
  const command = promisify(client.send_command).bind(client);
  const writes = [], requests = [], answers = [], menu = [], stored = [];
  try {
    assert.equal(await command('exists', [cart]), 0);
    monitor.on('monitor', (_, args) => {
      if (args[0].toLowerCase() === 'setex' && args[1] === cart) writes.push(args.slice(2));
    });
    await promisify(monitor.monitor).call(monitor);
    const release = control && await separateAnswers(page, path);
    const message = page.getByText('Added to cart', { exact: true });
    const readMenu = async () => {
      await message.waitFor();
      timing.push(Date.now() - clock);
      menu.push((await page.locator('.carttotal').innerText()).trim());
    };
    const start = service.text.length;
    const timing = [], clock = Date.now();
    if (control) assert.equal(await command('client', ['pause', '5000']), 'OK');
    for (let turn = 1; turn <= 2; turn++) {
      if (!control && turn === 2) await message.waitFor({ state: 'hidden' });
      assert.equal((await page.locator('.message').innerText()).trim(), '');
      assert.equal(await page.locator('.productcart input').inputValue(), '1');
      const entry = {};
      await press(null, entry, async () => {
        const [request] = await Promise.all([
          page.waitForRequest(origin + path),
          page.locator('.productcart button').click(),
        ]);
        timing.push(Date.now() - clock);
        answers.push(request.response());
        if (!control || turn === 2) {
          await readMenu();
          if (control) {
            await message.waitFor({ state: 'hidden' });
            await release();
            await readMenu();
          }
        }
        return true;
      });
      requests.push(record(entry, origin, 'GET', path, '/api/cart/add/{cart}/STAN-1/1'));
      if (!control || turn === 2) {
        const { items, total } = JSON.parse(await command('get', [cart]));
        assert.equal(items.length, 1);
        assert.equal(items[0].sku, 'STAN-1');
        stored.push([items[0].qty, total]);
      }
    }
    const replies = [];
    for (const answer of answers) {
      const response = await answer;
      replies.push([response.status(), (await response.json()).total]);
    }
    const log = [];
    for (const line of service.text.slice(start).split('\n')) {
      if (!line.startsWith('{')) continue;
      const row = JSON.parse(line);
      if (row.req?.method === 'GET' && row.req.url === path.slice('/api/cart'.length)) {
        if (row.msg.startsWith('got product')) log.push('product');
        if (row.msg.startsWith('got cart')) log.push('cart');
      }
    }
    const totals = writes.map(([ttl, data]) => {
      assert.equal(ttl, '3600');
      return JSON.parse(data).total;
    });
    return { control, requests, log, totals, replies, menu, stored, timing };
  } finally { client.end(true); monitor.end(true); }
}

async function shop(pilot, record) {
  const services = ['catalogue', 'user', 'cart'].map((name, i) => app.startApp('/work/' + name, 'exec node server.js', {
    REDIS_HOST: '127.0.0.1', CATALOGUE_HOST: '127.0.0.1',
    MONGO_URL: 'mongodb://127.0.0.1:27017/' + (i ? 'users' : 'catalogue'),
    [name.toUpperCase() + '_SERVER_PORT']: String(8080 + i),
  }));
  try {
    for (let i = 0; i < services.length; i++) {
      const url = 'http://127.0.0.1:' + (8080 + i) + '/health';
      for (let n = 0; ; n++) {
        const health = await fetch(url).then(r => r.json()).catch(() => null);
        if (health?.[i === 2 ? 'redis' : 'mongo']) break;
        assert(!services[i].ended && n < 60, 'health ' + i);
        await delay(500);
      }
    }
    const results = [];
    for (const control of process.env.W4_CONTROL_ONLY ? [true] : [false, true]) {
      const { page, close } = await pilot.visit();
      try { results.push(await trial(page, services[2], control, record)); }
      finally { await close(); }
    }
    return results;
  } finally { await Promise.all(services.map((service, i) => app.stopApp(service, 8080 + i))); }
}
module.exports = shop;
