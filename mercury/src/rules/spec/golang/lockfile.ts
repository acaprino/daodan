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
  /** By `path@version` or `path@`. A target without a version is the folder at `Folder`. */
  Replace: Record<string, ({ Folder?: string } & Module) | undefined>;
  Use: null | string[];
}

// A workspace's members can come after the module requiring them. Only use files the
// provider actually visited, never open a path taken from a use or replace directive.
const manifests = new WeakMap<BaseProvider, Map<string, Manifest | null>>();

/** The module that a `replace` line is about. */
function replaced(line: string): string {
  return line.slice(0, line.lastIndexOf('@'));
}

/** What the first of `files` to replace the request puts in its place. */
function replacement(files: Manifest[], request: Module): Module | undefined {
  const key = request.Path + '@';
  for (const { Replace } of files) {
    const target = Replace[key + request.Version] ?? Replace[key];
    if (target) return target;
  }
  return undefined;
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
    for (const target of Object.values(parsed?.Replace ?? {})) {
      if (target && !target.Version)
        target.Folder = path.resolve(path.dirname(entry.fp), target.Path);
    }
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
    const target = replacement([mod], request);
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
  /** Where Go looks a replacement up, in its order: the go.work, then its members, the last first. */
  files: Manifest[];
  members: Set<string>;
  local: Set<string>;
  contested: Set<string>;
}

/**
 * The modules for which Go refuses a workspace, because its members replace them differently: two members give one line
 * different targets and the go.work replaces that module at no version (`makeMainModules`,
 * cmd/go/internal/modload/init.go), or the line for the very release asked differs from that of an earlier member
 * (`replacementFrom`, modfile.go). Only GOWORK=off builds a member then, each with its own go.mod.
 */
function findContested(work: Manifest, members: Manifest[]): Set<string> {
  const contested = new Set<string>();
  const decided = new Set(Object.keys(work.Replace).map((line) => replaced(line)));
  const lines = new Map<string, string>();
  for (const { Replace } of members) {
    for (const [line, target] of Object.entries(Replace)) {
      if (!target) continue;
      const to = target.Folder ?? `${target.Path}@${target.Version}`;
      if ((lines.get(line) ?? to) !== to && !decided.has(replaced(line)))
        contested.add(replaced(line));
      lines.set(line, to);
    }
  }
  for (const request of members.flatMap(({ Require }) => Require ?? [])) {
    const line = `${request.Path}@${request.Version}`;
    if (!lines.has(line) || replacement([work], request)) continue;
    let earlier: Module | undefined;
    for (const mod of members) {
      const exact = mod.Replace[line];
      if (earlier && exact && (exact.Path !== earlier.Path || exact.Version !== earlier.Version))
        contested.add(request.Path);
      earlier = replacement([mod], request) ?? earlier;
    }
  }
  return contested;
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
    const mods: Manifest[] = [];
    for (const member of members) {
      const mod = seen.get(path.join(member, 'go.mod'));
      if (!mod) continue;
      mods.push(mod);
      if (mod.Module) local.add(mod.Module);
    }
    workspaces.set(folder, {
      files: [work, ...mods.toReversed()],
      members,
      local,
      contested: findContested(work, mods),
    });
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
      // Go never replaces a member, and builds a path replacement from its folder.
      if (!request.Indirect || work?.local.has(request.Path)) continue;
      const alone = !work || work.contested.has(request.Path);
      const target = replacement(alone ? [mod] : work.files, request);
      if (target && !target.Version) continue;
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
