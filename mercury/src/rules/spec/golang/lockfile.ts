import path from 'node:path';

import { MAX_LOCKFILE_BYTES, readWasm } from '../../../lockfiles.js';
import { insideProject, packageComponent, projectPath } from '../packageManifest.js';

import type { AnalyserOptions } from '../../../analyser/index.js';
import type { Payload } from '../../../payload/index.js';
import type { BaseProvider } from '../../../provider/base.js';
import type { ComponentMatcher } from '../../../types/rule.js';

interface Module {
  Path: string;
  Version: string;
}

interface Manifest {
  Module: string;
  Require: ({ Indirect: boolean } & Module)[] | null;
  Replace: Record<string, Module | undefined>;
  Use: null | string[];
}

// A workspace's members can come after the module requiring them. Only use files the
// provider actually visited, never open a path taken from a use or replace directive.
const manifests = new WeakMap<BaseProvider, Map<string, Manifest | null>>();

function replacement(file: Manifest, request: Module): Module | undefined {
  const key = request.Path + '@';
  return file.Replace[key + request.Version] ?? file.Replace[key];
}

export const detectGolangLockfile: ComponentMatcher = async (files, provider) => {
  let mod: Manifest | null = null;
  let file = '';
  for (const entry of files) {
    if (entry.type !== 'file' || (entry.name !== 'go.mod' && entry.name !== 'go.work')) continue;
    const text = await provider.open(entry.fp, MAX_LOCKFILE_BYTES);
    const parsed = text
      ? ((await readWasm(entry.name, text).catch(() => null)) as Manifest | null)
      : null;
    let seen = manifests.get(provider);
    if (!seen) {
      seen = new Map();
      manifests.set(provider, seen);
    }
    seen.set(entry.fp, parsed);
    if (entry.name === 'go.mod') {
      file = entry.fp;
      mod = parsed;
    }
  }
  if (!mod) return false;

  // Only direct requirements are technology evidence. Preserve the existing direct
  // component's treatment of a path replacement inside the analysed copy.
  const modules = new Map<string, string>();
  const local = new Set<string>();
  for (const request of mod.Require ?? []) {
    if (request.Indirect) continue;
    const target = replacement(mod, request);
    if (
      target &&
      !target.Version &&
      insideProject(provider.basePath, { from: path.dirname(file), target: target.Path })
    ) {
      modules.set(request.Path, target.Path);
      local.add(request.Path);
    } else modules.set(request.Path, request.Version);
  }
  return packageComponent(null, {
    folderPath: file,
    ecosystem: 'golang',
    requirements: modules,
    file,
    local,
  });
};

interface Workspace {
  file: Manifest;
  members: Set<string>;
  local: Set<string>;
}

/** Keep indirect requirements as sited declarations, separate from direct dependency matches. */
export function declareGoIndirect(
  payload: Payload,
  { provider, inventory }: AnalyserOptions
): void {
  const seen = manifests.get(provider);
  if (!seen) return;
  manifests.delete(provider);
  const workspaces = new Map<string, Workspace>();
  for (const [file, work] of seen) {
    if (!work) {
      inventory?.readerGaps.push({
        path: projectPath(provider.basePath, file),
        reason: 'invalid-or-unsupported',
      });
      continue;
    }
    if (path.basename(file) !== 'go.work') continue;
    const folder = path.dirname(file);
    const members = new Set((work.Use ?? []).map((use) => path.resolve(folder, use)));
    // A member can be a sibling of the workspace folder. Only the importing module
    // needs to discover this go.work by walking up from its own directory.
    const local = new Set<string>();
    for (const member of members) {
      const name = seen.get(path.join(member, 'go.mod'))?.Module;
      if (name) local.add(name);
    }
    workspaces.set(folder, { file: work, members, local });
  }

  const active = (folder: string): undefined | Workspace => {
    let dir = folder;
    while (!workspaces.has(dir)) {
      if (dir === provider.basePath || path.dirname(dir) === dir) return undefined;
      dir = path.dirname(dir);
    }
    const work = workspaces.get(dir);
    return work?.members.has(folder) ? work : undefined;
  };
  for (const [file, mod] of seen) {
    if (!mod?.Require) continue;
    const work = active(path.dirname(file));
    for (const request of mod.Require) {
      if (!request.Indirect) continue;
      const target = (work && replacement(work.file, request)) ?? replacement(mod, request);
      if (target ? !target.Version : work?.local.has(request.Path)) continue;
      payload.declare({
        type: 'golang',
        name: target?.Path ?? request.Path,
        version: target?.Version ?? request.Version,
        path: file,
        group: 'indirect',
        ...(target && target.Path !== request.Path ? { alias: request.Path } : {}),
      });
    }
  }
}
