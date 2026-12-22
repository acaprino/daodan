// The runner ends every process of a step when the step ends, and only an action gets the token to save an artifact: so one
// action starts the window and saves its records every 5 minutes for the first hour and a half, then every 15.
import { DefaultArtifactClient } from '@actions/artifact';
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';

const out = resolve('result'), artifacts = new DefaultArtifactClient(), began = Date.now();
mkdirSync(out, { recursive: true });
// A person's environment: the token of this action and the other variables of the runner stay here.
const env = Object.fromEntries(Object.entries(process.env).filter(([name]) => !/^(CI|GITHUB_|RUNNER_|ACTIONS_|INPUT_|NODE_|npm_|RELEASE)/i.test(name)));
const script = (name, ...more) => ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', resolve('.github/window', name), ...more];
const window = spawn('pwsh.exe', script('start.ps1', process.execPath, resolve(process.env.RUNNER_TEMP, 'app/Daodan/Daodan.exe'), out), { env, stdio: 'inherit' });
const ended = new Promise(done => window.on('close', done));
const wait = ms => Promise.race([ended.then(code => ({ code })), new Promise(done => setTimeout(done, ms))]);
for (let end; !end;) {
  end = await wait((Date.now() - began < 90 * 60000 ? 5 : 15) * 60000);
  spawnSync('pwsh.exe', script('collect.ps1'), { stdio: 'inherit', timeout: 120000 });
  const minute = String(Math.round((Date.now() - began) / 60000)).padStart(3, '0');
  const files = readdirSync(out, { recursive: true, withFileTypes: true }).filter(one => one.isFile()).map(one => resolve(one.parentPath, one.name));
  await artifacts.uploadArtifact(`${process.env.INPUT_NAME}-${end ? 'end' : minute}`, files, out, { retentionDays: 7 })
    .catch(error => console.log(`minute ${minute}: not saved, ${error.message}`));
  if (end) process.exit(end.code);
}
