// The program as it was released: downloaded once, checked against the SHA-256 GitHub publishes, never compiled here.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { Stop } from './outcome.mjs';

/** The folder of the unpacked release of `app`, under `root`, with the name and the SHA-256 of what was downloaded. */
export async function program({ repo, version, asset }, root) {
  const folder = path.join(root, `${repo.replace('/', '-')}-${version}`);
  const mark = path.join(folder, 'release.json');
  const known = () => ({ folder, ...JSON.parse(fs.readFileSync(mark, 'utf8')) });
  if (fs.existsSync(mark)) return known();
  const answer = await fetch(`https://api.github.com/repos/${repo}/releases/tags/${version}`);
  if (!answer.ok) throw new Stop('RELEASE_NOT_FOUND');
  const file = (await answer.json()).assets.find((one) => one.name.endsWith(asset));
  if (!file?.digest?.startsWith('sha256:')) throw new Stop('PACKAGE_WITHOUT_SHA256');
  console.log(`PROGRAM\tdownloading ${file.name}, ${Math.round(file.size / 1e6)} MB`);
  const bytes = Buffer.from(await (await fetch(file.browser_download_url)).arrayBuffer());
  if (createHash('sha256').update(bytes).digest('hex') !== file.digest.slice(7)) throw new Stop('SHA256_MISMATCH');
  // Unpacked beside its place and then renamed: a download cut short is never taken for the program.
  const partial = `${folder}.partial`;
  fs.rmSync(partial, { recursive: true, force: true });
  fs.mkdirSync(partial, { recursive: true });
  const zip = path.join(partial, file.name);
  fs.writeFileSync(zip, bytes);
  execFileSync(path.join(process.env.SystemRoot, 'System32/tar.exe'), ['-xf', zip, '-C', partial]);
  fs.rmSync(zip);
  fs.writeFileSync(path.join(partial, 'release.json'), JSON.stringify({ file: file.name, sha256: file.digest.slice(7) }));
  fs.rmSync(folder, { recursive: true, force: true });
  fs.renameSync(partial, folder);
  return known();
}
