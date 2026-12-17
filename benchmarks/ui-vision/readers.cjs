'use strict';
// Adapters for two fixed fixtures. Midscene's custom action API describes one native press.
// A Tap alone would lose the identity of the control and would require sending an image on every turn.
const assert = require('node:assert/strict');
const { defineAction } = require('@midscene/core/device');
const { z } = require('@midscene/core');

function readers(observe) {
  let current, approved;
  return {
    async capture(messages, turn) {
      current = approved = null;
      const view = await observe();
      const refs = new Map(view.buttons.map((name, i) => ['s' + turn + 'r' + i, { name, i }]));
      assert(view.image ? !refs.size && view.reader === 'midscene' : refs.size || view.title);
      current = { view, refs };
      const controls = Array.from(refs, ([ref, { name }]) => ({ ref, name }));
      messages.push({ role: 'user', content: JSON.stringify({ reader: view.reader, title: view.title, controls }) });
      return { messages, reader: view.reader, image: view.image || null };
    },
    async authorize(name, param) {
      const reading = current;
      current = approved = null; // No second attempt with this observation, even after a refusal.
      if (!reading) return false;
      const { view, refs } = reading;
      if (name === 'PressRef' && refs.has(param?.ref)) {
        const { i } = refs.get(param.ref);
        approved = { name, run: () => view.press(i) };
      } else if (name === 'Tap' && view.image) {
        const point = [...param.locate.center];
        if (await view.canTap(point)) approved = { name, point, run: tap => view.tap(tap) };
      }
      return !!approved;
    },
    actions(space, abort) {
      const tap = space.find(action => action.name === 'Tap');
      assert(tap);
      const dispatch = name => async (...args) => {
        const action = approved;
        approved = null;
        try {
          assert(action?.name === name);
          if (action.point) assert.deepEqual(args[0].locate.center, action.point);
          await action.run(() => tap.call(...args));
        }
        catch { abort(); } // Unknown effect. Never ask for a retry by coordinates.
      };
      return [
        defineAction({
          name: 'PressRef',
          description: 'For native controls use only PressRef with an exact ref from the current view. ' +
            'Use Tap only when reader is midscene and the current view is an image.',
          paramSchema: z.object({ ref: z.string() }).strict(),
          call: dispatch('PressRef'),
        }),
        { ...tap, call: dispatch('Tap') },
      ];
    },
  };
}

function browser(page, session, stats, allowCanvas) {
  return readers(async () => {
    const view = await session.observe();
    assert(view);
    if (allowCanvas && !view.buttons.length && await page.locator('canvas').isVisible()) {
      const frame = async () => 'data:image/png;base64,' + (await page.screenshot({ scale: 'css' })).toString('base64');
      const image = await frame();
      const count = await page.evaluate(() => window.fixture.events.length);
      return {
        reader: 'midscene', buttons: [], image,
        async canTap(point) {
          const fresh = await session.observe();
          return fresh && !fresh.buttons.length && await frame() === image &&
            await page.evaluate(([x, y]) => document.elementFromPoint(x, y) instanceof HTMLCanvasElement, point);
        },
        async tap(tap) {
          await tap();
          const events = await page.evaluate(() => window.fixture.events);
          assert(events.length === count + 1 && events[count].trusted);
          stats.dispatch.push('executed');
        },
      };
    }
    const status = page.getByRole('status');
    return {
      reader: 'playwright', buttons: view.buttons,
      title: await status.isVisible() ? await status.innerText() : view.heading,
      async press(i) {
        const result = await session.act({ snapshot_id: view.snapshot_id, ref: 'r' + i });
        stats.dispatch.push(result.status);
        assert(result.status === 'executed' && result.hit === view.buttons[i]);
      },
    };
  });
}

function desktop(device, observe, inside, allowed, native) {
  const { readWindow, pressWindow } = require('../../daodan/core/dynamic/app.cjs');
  const { convertBase64ImageToJpeg } = require('@midscene/shared/img');
  const frame = async () => convertBase64ImageToJpeg(await device.screenshotBase64());
  return readers(async () => {
    const reading = native ? await readWindow(1) : null;
    const { title, count } = await observe();
    if (native) assert(reading.apps === 1 && !reading.cut);
    const buttons = native ? reading.controls.map(c => c.name) : [];
    assert(buttons.every(name => allowed.includes(name)));
    if (native && (buttons.length || title)) return {
      reader: reading.by || 'atspi', title, buttons,
      async press(i) {
        // Only the fixture callback count is available here. No project recorder runs in the probe.
        const marks = [];
        const recorder = { async mark() { marks.push((await observe()).count); return { ok: true, sites: [] }; } };
        const report = await pressWindow({ ...reading, controls: [reading.controls[i]] }, recorder, {}, title);
        assert(report.totals.pressed === 1);
        assert.deepEqual(marks, [count, count + 1]);
      },
    };
    // Only the synthetic canvas or the fixture with readers disabled permits visual input.
    if (native) assert(reading.roles.Canvas === 1);
    const image = await frame();
    return {
      reader: 'midscene', buttons: [], image,
      async canTap(point) {
        if (!inside(point) || (await observe()).count !== count) return false;
        if (native) {
          const fresh = await readWindow(1);
          if (fresh.apps !== 1 || fresh.cut || fresh.roles.Canvas !== 1 || fresh.controls.length) return false;
        } else if (count) return false;
        return await frame() === image;
      },
      async tap(tap) {
        await tap();
        assert.equal((await observe()).count, count + 1);
      },
    };
  });
}

module.exports = { readers, browser, desktop };
