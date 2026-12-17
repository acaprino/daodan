'use strict';
// The same one-shot channel for native controls and optional image crops on any surface.
// Driver handles, target identity, coordinates on the real surface and receipts stay local.
const { randomUUID } = require('node:crypto');

async function drive({ input, send }, { observe, press, capture, point }) {
  let view = await observe(), frame;
  send(view);
  try {
    for await (const line of input) {
      const command = JSON.parse(line);
      if (command === false) break;
      const previous = frame;
      frame = null;
      let reply;
      try {
        const size = Object.keys(command).length;
        if (!view || command.snapshot_id !== view.snapshot_id) reply = { status: 'stale' };
        else if (size === 2 && command.capture === true && view.capture && !previous) {
          const updated = await observe();
          if (!updated?.capture) reply = { status: 'stale' };
          else {
            frame = await capture();
            frame.id = randomUUID();
            reply = { status: 'captured', view: updated, image_id: frame.id, png: frame.png.toString('base64'),
              width: frame.width, height: frame.height };
          }
        } else if (size === 4 && typeof command.image_id === 'string' && view.point) {
          const { image_id, x, y } = command;
          if (!previous || previous.id !== image_id) reply = { status: 'stale' };
          else if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 ||
                   x >= previous.width || y >= previous.height) reply = { status: 'denied' };
          else reply = await point({ x, y }, previous);
        } else if (size === 2 && typeof command.ref === 'string') reply = await press(command);
        else reply = { status: 'denied' };
      } catch { reply = { status: 'blocked' }; }
      finally { await previous?.dispose?.(); }
      view = reply.view;
      send(reply);
    }
  } finally { await frame?.dispose?.(); }
}

module.exports = { drive };
