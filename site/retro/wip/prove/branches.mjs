import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const browser = await chromium.launch(process.platform === 'win32' ? { channel: 'chrome' } : {});
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const start = Date.now();
  await page.clock.install({ time: start });
  await page.goto('http://127.0.0.1:8765/retro/');
  await page.waitForSelector('.hero__holo.is-live');
  // Hide the foreground and corner marks. Both sources of light run in the real shader.
  await page.addStyleTag({ content: '.hero .wrap, .hero::before, .hero::after { visibility: hidden }' });
  await page.clock.pauseAt(start + 60000);
  await page.clock.runFor(960);
  const clip = await page.locator('.hero').boundingBox();
  const capture = async () => (await page.screenshot({ clip })).toString('base64');
  const before = await capture();
  await page.mouse.move(420, clip.y + 196);
  await page.clock.runFor(80);
  const early = await capture();
  await page.clock.runFor(624);
  const midway = await capture();
  await page.clock.runFor(704);
  const late = await capture();
  await page.mouse.move(300, clip.y + 196);
  await page.clock.runFor(1920);
  const second = await capture();
  await page.clock.runFor(1920);
  const resumed = await capture();
  const [auto, first, middle, next, trail, back] = await page.evaluate(async images => {
    const pixels = await Promise.all(images.map(async src => {
      const img = new Image();
      img.src = 'data:image/png;base64,' + src;
      await img.decode();
      const ctx = new OffscreenCanvas(img.width, img.height).getContext('2d');
      ctx.drawImage(img, 0, 0);
      return ctx.getImageData(0, 0, img.width, img.height);
    }));
    const [base] = pixels;
    const row = base.height / 12;
    const col = row * Math.sqrt(3) / 2;
    const gap = n => Math.abs(n - col * Math.round(n / col));
    return pixels.map(frame => {
      let near = 0, far = 0, bent = 0, automatic = 0;
      for (let i = 1; i < frame.data.length; i += 4) {
        const x = (i >> 2) % base.width + 0.5;
        // The mouse cannot reach this strip. Only the automatic wave can light it.
        if (x > 850 && frame.data[i] > 120) automatic++;
        if (frame.data[i] - base.data[i] < 40 || x > 850) continue;
        const y = Math.floor((i >> 2) / base.width) + 0.5;
        const distance = Math.hypot(x - 420, y - 196);
        if (distance < 90) near++;
        // Measure outward travel to the left of the cursor, clear of the fading wave on the right.
        if (x < 420 && distance > 210) far++;
        // Exclude the node rings. Strokes must lie on one of the three isometric axes.
        const j = y / row - Math.round(x / col) / 2;
        if (Math.hypot(gap(x), row * (j - Math.round(j))) < 10) continue;
        const dy = y * Math.sqrt(3) / 2;
        if (Math.min(gap(x), gap(dy + x / 2), gap(dy - x / 2)) > 2.5) bent++;
      }
      return { near, far, bent, automatic };
    });
  }, [before, early, midway, late, second, resumed]);
  console.log({ auto, first, middle, next, trail, back, errors });
  assert.deepEqual(errors, []);
  assert.ok(auto.automatic > 100, 'The automatic wave must be visible before the first move');
  assert.equal(middle.automatic + next.automatic + trail.automatic, 0, 'Only the pointer lights the graph during interaction');
  assert.ok(back.automatic > 100, 'The automatic wave must return after the last trail');
  assert.equal(first.bent + next.bent, 0, 'Pointer must never pull strokes off the grid');
  assert.ok(first.near > 40, 'Nearby branches light up on contact');
  assert.equal(first.far + middle.far, 0, 'The light must still be within 210 pixels after 704 ms');
  assert.ok(next.far > 80, 'Light travels along branches away from the mouse');
} finally {
  await browser.close();
}
