// The video of a run and a picture of each case. They stay in the folder of the run; report.mjs links them to each step.
// From qamille-enterprise/collaudo/ripresa.mjs.
import fs from 'node:fs';
import path from 'node:path';

export class Recording {
  constructor(folder) {
    Object.assign(this, { folder, videos: 0, page: null, video: null, began: 0 });
    fs.mkdirSync(path.join(folder, 'images'), { recursive: true });
  }

  /** A new video from here on: a restart of the app closes the one before. Without its video a run still goes on. */
  async start(page) {
    this.page = page;
    this.video = null;
    const file = `video-${++this.videos}.webm`;
    try {
      const size = await page.evaluate(() => ({ width: window.innerWidth, height: window.innerHeight }));
      await page.screencast.start({ path: path.join(this.folder, file), size, quality: 60, fps: 10 });
      this.video = file;
      this.began = performance.now();
    } catch { console.log('VIDEO\tNOT_STARTED'); }
  }

  /** Where the case that starts now is: the video and the second. */
  now() { return this.video ? { video: this.video, second: Math.round((performance.now() - this.began) / 100) / 10 } : null; }

  /** `page`: the one the app shows now, when it is no longer the one of the video. */
  async picture(name, page = this.page) {
    await page?.screenshot({ path: path.join(this.folder, 'images', `${name}.jpg`), type: 'jpeg', quality: 70, timeout: 5000 }).catch(() => {});
  }

  async stop() {
    if (this.video) await this.page.screencast.stop().catch(() => console.log('VIDEO\tNOT_STOPPED'));
    this.video = null;
  }
}
