// Read the project-installed Nx CLI in Daodan's container. Do not execute discovered targets.
import { execFileSync } from 'node:child_process';

const cli = './node_modules/.bin/nx';
const options = { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 60_000, maxBuffer: 8 * 1024 ** 2 };
const say = (args) => JSON.parse(execFileSync(cli, ['show', ...args, '--json'], options));
const detail = (error) => String(error.stderr?.trim() || error.message).slice(-400);

try {
  const names = say(['projects']);
  if (!Array.isArray(names)) throw new Error('Nx did not list project names');
  const projects = [];
  const gaps = [];
  for (const name of names) {
    if (typeof name !== 'string' || !name || name.startsWith('-')) {
      gaps.push('Nx listed an invalid project name');
      continue;
    }
    try {
      const { root, targets } = say(['project', name]);
      if (typeof root !== 'string') throw new Error('Nx did not return a project root');
      projects.push({ name, root, targets: Object.keys(targets ?? {}) });
    } catch (error) {
      gaps.push(`${name}: ${detail(error)}`);
    }
  }
  process.stdout.write(`${JSON.stringify({ projects, gaps })}\n`);
} catch (error) {
  process.stderr.write(`Nx workspace listing: ${detail(error)}\n`);
  process.exitCode = 1;
}
