// Read the project-installed Nx CLI in Daodan's container. Do not execute discovered targets.
import { execFileSync } from 'node:child_process';
import { readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const cli = './node_modules/.bin/nx';
const options = { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 60_000, maxBuffer: 16 * 1024 ** 2 };
const detail = (error) => String(error.stderr?.trim() || error.message).slice(-400);

function pickTarget(spec) {
  if (!spec || typeof spec !== 'object') return {};
  const out = {};
  if (typeof spec.executor === 'string') out.executor = spec.executor;
  if (spec.options && typeof spec.options === 'object') {
    const opts = {};
    for (const key of ['command', 'commands', 'script', 'cwd', 'port', 'buildTarget']) {
      if (key in spec.options) opts[key] = spec.options[key];
    }
    if (Object.keys(opts).length) out.options = opts;
  }
  if (spec.configurations && typeof spec.configurations === 'object') {
    const names = Object.keys(spec.configurations);
    if (names.length) out.configurations = names;
  }
  if (Array.isArray(spec.dependsOn) && spec.dependsOn.length) {
    out.dependsOn = spec.dependsOn
      .map((item) => (typeof item === 'string' ? item : item && typeof item.target === 'string' ? item.target : null))
      .filter(Boolean);
  }
  if (typeof spec.continuous === 'boolean') out.continuous = spec.continuous;
  return out;
}

function fromGraph() {
  const file = join(tmpdir(), `daodan-nx-graph-${process.pid}.json`);
  try {
    execFileSync(cli, ['graph', `--file=${file}`], options);
    const raw = JSON.parse(readFileSync(file, 'utf8'));
    const graph = raw?.graph;
    if (!graph || typeof graph.nodes !== 'object') throw new Error('Nx graph returned no nodes');
    const deps = graph.dependencies && typeof graph.dependencies === 'object' ? graph.dependencies : {};
    const projects = [];
    for (const [name, node] of Object.entries(graph.nodes)) {
      const data = node?.data;
      if (!data || typeof data.root !== 'string') continue;
      const targets = {};
      for (const [tName, spec] of Object.entries(data.targets ?? {})) targets[tName] = pickTarget(spec);
      const edges = Array.isArray(deps[name])
        ? [...new Set(deps[name].map((edge) => edge?.target).filter((t) => typeof t === 'string' && t in graph.nodes))]
        : [];
      projects.push({
        name,
        root: data.root,
        projectType: typeof data.projectType === 'string' ? data.projectType : null,
        targets,
        dependsOn: edges,
      });
    }
    return { projects, gaps: [] };
  } finally {
    try { rmSync(file, { force: true }); } catch {}
  }
}

function fromShow() {
  const say = (args) => JSON.parse(execFileSync(cli, ['show', ...args, '--json'], options));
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
      const { root, projectType, targets } = say(['project', name]);
      if (typeof root !== 'string') throw new Error('Nx did not return a project root');
      const mapped = {};
      for (const [tName, spec] of Object.entries(targets ?? {})) mapped[tName] = pickTarget(spec);
      projects.push({
        name,
        root,
        projectType: typeof projectType === 'string' ? projectType : null,
        targets: mapped,
        dependsOn: [],
      });
    } catch (error) {
      gaps.push(`${name}: ${detail(error)}`);
    }
  }
  return { projects, gaps };
}

try {
  let result;
  try {
    result = fromGraph();
  } catch (error) {
    result = fromShow();
    result.gaps.push(`Nx show lists projects without graph edges. Check nx graph in the container. ${detail(error)}`);
  }
  process.stdout.write(`${JSON.stringify(result)}\n`);
} catch (error) {
  process.stderr.write(`Nx workspace listing: ${detail(error)}\n`);
  process.exitCode = 1;
}
