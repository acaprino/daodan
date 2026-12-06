// Daodan's script for `premap/angular_workspace.py`, run in Daodan's container in the folder of an Angular workspace whose
// packages are restored. It reads the workspace with the project's own `@angular-devkit/core`, `workspaces.readWorkspace`
// (the reader the Angular CLI runs on `angular.json` or `.angular.json`), over a host of the folder's files that writes
// nothing, and prints, as JSON, `{projects: [{name, root, targets: {<target>: {builder, port, configurations,
// defaultConfiguration}}}]}`: each project with its root as the workspace writes it and each target with its builder,
// the `port` of its options where that is an integer the workspace writes, the names of its configurations and its
// default one. Exit 3: neither the folder nor its `@angular/cli` resolves `@angular-devkit/core`.
// Exit 4: the one it has exports no `workspaces.readWorkspace`. Exit 5: the reader refused the workspace.
import fs from 'node:fs';
import { createRequire } from 'node:module';

function stop(message, code) {
  process.stderr.write(`daodan-angular-workspace: ${message}\n`);
  process.exit(code);
}
const first = (error) => String(error?.message ?? error).split('\n')[0].slice(0, 300);

const folder = process.cwd();
const from = createRequire(`${folder}/`);
// the folder's own package, else the one its `@angular/cli` depends on (a strict layout, pnpm's, hoists no dependency of a
// dependency)
const places = [() => from.resolve('@angular-devkit/core'),
  () => createRequire(from.resolve('@angular/cli/package.json')).resolve('@angular-devkit/core')];
let core;
let failure;
for (const place of places) {
  try {
    core = from(place());
    break;
  } catch (error) {
    failure = failure ?? error;
  }
}
if (!core) stop(`@angular-devkit/core is not installed for ${folder}: ${first(failure)}`, 3);
if (typeof core.workspaces?.readWorkspace !== 'function') stop('this @angular-devkit/core exports no workspaces.readWorkspace', 4);

const host = {  // `workspaces.WorkspaceHost`
  readFile: (path) => fs.promises.readFile(path, 'utf8'),
  writeFile: async (path) => { throw new Error(`${path}: the workspace is read, never written`); },
  isFile: (path) => fs.promises.stat(path).then((found) => found.isFile(), () => false),
  isDirectory: (path) => fs.promises.stat(path).then((found) => found.isDirectory(), () => false),
};
let workspace;
try {
  ({ workspace } = await core.workspaces.readWorkspace(folder, host));
} catch (error) {
  stop(`readWorkspace: ${first(error)}`, 5);
}
const projects = [];
for (const [name, project] of workspace.projects) {
  const targets = {};
  for (const [target, definition] of project.targets) {
    const port = definition.options?.port;
    const configurations = Object.keys(definition.configurations ?? {});
    targets[target] = {
      builder: definition.builder, ...(Number.isInteger(port) ? { port } : {}),
      ...(configurations.length ? { configurations } : {}),
      ...(definition.defaultConfiguration ? { defaultConfiguration: definition.defaultConfiguration } : {}),
    };
  }
  projects.push({ name, root: project.root, targets });
}
process.stdout.write(`${JSON.stringify({ projects })}\n`);
