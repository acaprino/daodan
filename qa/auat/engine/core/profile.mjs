// Tauri keeps the window's place and theme in the real Roaming folder, whatever the environment says. On a PC that folder is the
// person's: it is copied before a run and put back after it, also by the next run when this one was cut short.
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { Stop } from './outcome.mjs';

const print = (folder) => JSON.stringify(!fs.existsSync(folder) ? [] : fs.readdirSync(folder, { recursive: true }).sort()
  .filter((name) => fs.statSync(path.join(folder, name)).isFile())
  .map((name) => [name, createHash('sha256').update(fs.readFileSync(path.join(folder, name))).digest('hex')]));

/** `mine`: the person's folder. `aside`: where its copy waits; while it exists there is something to put back. */
export function putBack(mine, aside) {
  if (!fs.existsSync(aside)) return false;
  const copy = path.join(aside, 'copy');
  fs.rmSync(mine, { recursive: true, force: true, maxRetries: 20, retryDelay: 250 });
  if (fs.existsSync(copy)) fs.cpSync(copy, mine, { recursive: true });
  if (print(mine) !== print(copy)) throw new Stop('PERSONAL_FILES_NOT_RESTORED');
  fs.rmSync(aside, { recursive: true });
  return true;
}
export function setAside(mine, aside) {
  putBack(mine, aside);
  // The copy is made beside and renamed: half a copy must never be put back.
  const partial = `${aside}.partial`;
  fs.rmSync(partial, { recursive: true, force: true });
  fs.mkdirSync(partial, { recursive: true });
  if (fs.existsSync(mine)) fs.cpSync(mine, path.join(partial, 'copy'), { recursive: true });
  if (print(mine) !== print(path.join(partial, 'copy'))) throw new Stop('COPY_FAILED');
  fs.renameSync(partial, aside);
}
