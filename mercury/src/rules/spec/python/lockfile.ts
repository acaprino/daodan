import path from 'node:path';

import { parser } from '@lezer/python';
import { parse as parseToml } from 'smol-toml';

import { append, portablePath } from '../../../common/helpers.js';
import { l } from '../../../common/log.js';
import { requirementsName } from '../../../managerFiles.js';
import { Payload } from '../../../payload/index.js';
import { detectLicense } from '../licenses/index.js';
import { closing, sourceText, tokens } from '../manifestTokens.js';
import { isRecord } from '../packageManifest.js';

import type { ProviderFile } from '../../../provider/base.js';
import type { Dependency } from '../../../types/index.js';
import type { ComponentMatcher } from '../../../types/rule.js';
import type { Token } from '../manifestTokens.js';

const PROJECT = 'pyproject.toml';
// Beside the names of its manager (`requirementsName`), every `.txt` of a `requirements` folder, as Dependabot reads
// them (`requirements/base.txt`): a file name, text without grammar.
export const requirementsText = /(?:^|\/)requirements\/[^/]*\.txt$/;
// A directive, a local path or a URL without an `egg` cannot establish a distribution name. Nor does a line with a sign
// that is no operator of PEP 508: a setting of another tool (`password = …`) is refused by pip, and can be a secret.
const requirement =
  /^([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)(?:\[[\w., -]+\])?\s*(?=$|[;@(]|(?:[<>]=?|[!~]=|===?)(?![<>=]))/;

/** PEP 503: names that differ only in case and in runs of `-`, `_` and `.` are one distribution. */
const normalized = (name: string): string => name.toLowerCase().replaceAll(/[-_.]+/g, '-');

/**
 * A requirement line, in the form PEP 508 gives it when pip's older one names a URL by its `egg` fragment, editable or
 * not: `-e git+https://…@main#egg=demo ; …` is `demo @ git+https://…@main#egg=demo ; …`. pip ends the URL at a semicolon
 * followed by a space. Only an address with a host is another distribution: a path or a `file:` URL is a local one.
 * https://pip.pypa.io/en/stable/topics/vcs-support/#url-fragments
 */
function directReference(line: string): string {
  const address = line.replace(/^(?:-e|--editable)[\s=]*/, '');
  let url: URL;
  try {
    url = new URL(address);
  } catch {
    return line;
  }
  if (!url.host || url.protocol.endsWith('file:')) return line;
  const egg = new URLSearchParams(url.hash.slice(1)).get('egg') ?? '';
  const name = requirement.exec(egg)?.[1];
  return name ? `${name} @ ${address.replace(/;\s/, ' ; ')}` : line;
}

/** A PEP 508 direct reference to a `file:` URL (`name @ file:///…`, as PDM writes a path) names a local distribution. */
function localReference(specifier: string): boolean {
  if (!specifier.startsWith('@')) return false;
  try {
    return new URL(specifier.slice(1).trim()).protocol === 'file:';
  } catch {
    return false;
  }
}

/**
 * The distributions that `[tool.uv.sources]` takes from the workspace (`workspace = true`) or from a local path
 * (`path = …`), by normalised name: they are not external packages. A git, url or index source is external. A list
 * of sources, one per marker, is local only when every source in it is.
 */
function uvLocalSources(tool: unknown): Set<string> {
  const local = new Set<string>();
  const sources = isRecord(tool) && isRecord(tool.uv) ? tool.uv.sources : undefined;
  if (!isRecord(sources)) return local;
  const isLocal = (source: unknown): boolean =>
    isRecord(source) && (source.workspace === true || typeof source.path === 'string');
  for (const [name, value] of Object.entries(sources)) {
    const entries: unknown[] = Array.isArray(value) ? value : [value];
    if (entries.length > 0 && entries.every((entry) => isLocal(entry))) local.add(normalized(name));
  }
  return local;
}

// uv tree runs in the native model. For the static scan the v1 lock already
// records the selected index. Never copy a URL or count an artifact as an index.
function usesPyPI(text: string): boolean {
  let lock: Record<string, unknown>;
  try {
    lock = parseToml(text);
  } catch {
    return false;
  }
  if (lock.version !== 1 || !Array.isArray(lock.package)) return false;
  return lock.package.some((pkg: unknown) => {
    if (!isRecord(pkg) || typeof pkg.name !== 'string' || !pkg.name || !isRecord(pkg.source))
      return false;
    const index = pkg.source.registry;
    return index === 'https://pypi.org/simple' || index === 'https://pypi.org/simple/';
  });
}

export const detectPythonLockfile: ComponentMatcher = async (files, provider) => {
  const manifests: Payload[] = [];
  // uv's project layout pairs these siblings. A PEP 751 pylock file has no such owner.
  const uvLock = files.find((item) => item.type === 'file' && item.name === 'uv.lock');
  for (const file of files) {
    if (file.type === 'file' && file.name === PROJECT) {
      const content = await provider.open(file.fp);
      if (!content) {
        continue;
      }

      const pl = parsePyproject(content, file);
      if (pl === false) continue;
      if (uvLock) {
        pl.addTech('uv', {
          reason: ['uv.lock beside pyproject.toml'],
          evidence: [{ kind: 'file', value: uvLock.name, path: uvLock.fp }],
        });
        const lock = await sourceText(provider, uvLock.fp);
        if (lock && usesPyPI(lock)) {
          pl.addTech('pypi', {
            reason: ['PyPI registry in uv.lock'],
            evidence: [{ kind: 'file', value: 'pypi.org', path: uvLock.fp }],
          });
        }
      }
      manifests.push(pl);
    } else if (
      file.type === 'file' &&
      [requirementsName, requirementsText].some((name) => name.test(portablePath(file.fp)))
    ) {
      const content = await provider.open(file.fp);
      if (!content) {
        continue;
      }

      const pl = new Payload({
        name: null,
        folderPath: path.dirname(file.fp),
      });
      parseRequirementsTxt(content, { pl, file: file.fp });

      manifests.push(pl);
    } else if (
      file.type === 'file' &&
      ['Pipfile', 'hatch.toml', 'setup.cfg', 'setup.py'].includes(file.name)
    ) {
      const content = await provider.open(file.fp);
      if (!content) continue;
      const pl = new Payload({ name: null, folderPath: path.dirname(file.fp) });
      const site = { pl, file: file.fp };
      const read =
        file.name === 'Pipfile'
          ? pipfile(content, site)
          : file.name === 'hatch.toml'
            ? hatchToml(content, site)
            : file.name === 'setup.cfg'
              ? setupCfg(content, site)
              : setupPy(content, site);
      if (read.length === 0) continue;
      pl.dependencies = read;
      pl.addDependencyTechs(
        read.map(([, name]) => name),
        { type: 'python', file: file.fp }
      );
      manifests.push(pl);
    } else {
      continue;
    }
  }

  return manifests.length > 0 ? manifests : false;
};

/**
 * `line` up to the first `marker`, a pattern that starts with one whitespace character. Removing `\s+…$` instead
 * would rescan a long run of spaces from each of its positions.
 */
function before(line: string, marker: RegExp): string {
  const cut = line.search(marker);
  return cut === -1 ? line : line.slice(0, cut).trimEnd();
}

/**
 * Whether `specifier` is versions alone, bare or in parentheses, with a comma after each. With more text beside them
 * (`==1.0 other==2.0`, `==1.0#note`) pip refuses the line, and that text can be a secret.
 */
function isVersions(specifier: string): boolean {
  const clauses = (/^\((.*)\)$/.exec(specifier)?.[1] ?? specifier).split(',');
  if (clauses.at(-1)?.trim() === '') clauses.pop();
  return clauses.every((clause) => /^\s*(?:[<>]=?|[!~]=|===?)\s*[^\s#()]+\s*$/.test(clause));
}

function requirements(
  lines: unknown[],
  site?: { pl: Payload; file: string; local?: Set<string>; numbered?: boolean }
): Dependency[] {
  const dependencies: Dependency[] = [];
  for (const [index, raw] of lines.entries()) {
    if (typeof raw !== 'string') continue;
    const line = directReference(before(raw.trim(), /\s#/));
    const match = requirement.exec(line);
    if (!match) continue;
    const tail = line.slice(match[0].length);
    // A semicolon inside a URL is data. PEP 508 requires whitespace before its marker.
    const cut = tail.startsWith('@') ? tail.search(/(?<=\s);/) : tail.indexOf(';');
    const specifier = (cut === -1 ? tail : tail.slice(0, cut)).trim();
    if (localReference(specifier)) continue;
    if (!specifier.startsWith('@') && !isVersions(specifier)) continue;
    if (site && !site.local?.has(normalized(match[1]))) {
      const marker = cut === -1 ? '' : tail.slice(cut + 1).trim();
      site.pl.declare({
        type: 'python',
        name: match[1],
        path: site.file,
        version: specifier,
        ...(site.numbered && { line: index + 1 }),
        ...(marker && { marker }),
      });
    }
    const version = /^\(?\s*[~!=<>]+\s*([^,\s)]+)/.exec(specifier)?.[1] || 'latest';
    dependencies.push(['python', match[1], version]);
  }
  return dependencies;
}

/** Pipenv's `[packages]` and `[dev-packages]`: a version string, or a table; a local path or file is not external. */
function pipfile(content: string, { pl, file }: { pl: Payload; file: string }): Dependency[] {
  let json: Record<string, unknown>;
  try {
    json = parseToml(content);
  } catch {
    return [];
  }
  const dependencies: Dependency[] = [];
  for (const table of [json.packages, json['dev-packages']]) {
    if (!isRecord(table)) continue;
    for (const [name, entry] of Object.entries(table)) {
      if (typeof entry === 'string') {
        pl.declare({ type: 'python', name, path: file, version: entry });
        dependencies.push(['python', name, entry === '*' ? 'latest' : entry]);
      } else if (isRecord(entry) && !('path' in entry)) {
        if (
          'file' in entry &&
          (typeof entry.file !== 'string' || !/^https?:\/\//i.test(entry.file))
        )
          continue;
        pl.declare({
          type: 'python',
          name,
          path: file,
          version: typeof entry.version === 'string' ? entry.version : undefined,
          ...(typeof entry.markers === 'string' && { marker: entry.markers }),
        });
        dependencies.push([
          'python',
          name,
          typeof entry.version === 'string' && entry.version !== '*' ? entry.version : 'latest',
        ]);
      }
    }
  }
  return dependencies;
}

/** Hatch's standalone `hatch.toml` `[envs.*.{dependencies,extra-dependencies}]` PEP 508 arrays. */
function hatchToml(content: string, site: { pl: Payload; file: string }): Dependency[] {
  let json: Record<string, unknown>;
  try {
    json = parseToml(content);
  } catch {
    return [];
  }
  const envs = isRecord(json.envs) ? json.envs : undefined;
  if (!envs) return [];
  const groups: unknown[] = [];
  for (const env of Object.values(envs)) {
    if (isRecord(env)) groups.push(env.dependencies, env['extra-dependencies']);
  }
  return requirements(groups.filter((group) => Array.isArray(group)).flat(), site);
}

/**
 * setuptools' `[options] install_requires` and `[options.extras_require]` of `setup.cfg`, read as Python's configparser
 * reads them: `key = value` or `key: value`, the value going on over the indented lines that follow, `#` and `;` lines
 * are comments. No INI reader is a dependency of this package, and the two keys need nothing more.
 */
function setupCfg(content: string, site: { pl: Payload; file: string }): Dependency[] {
  const lines: string[] = [];
  let section = '';
  let wanted = false;
  let optionIndent = Infinity;
  for (const raw of content.split(/\r?\n/)) {
    if (!raw.trim() || /^\s*[#;]/.test(raw)) continue;
    const indent = raw.length - raw.trimStart().length;
    if (indent > optionIndent) {
      if (wanted) lines.push(raw.trim());
      continue;
    }
    const header = /^\[([^\]]+)\]\s*$/.exec(raw.trimStart());
    if (header) {
      section = header[1].trim();
      optionIndent = Infinity;
      wanted = false;
      continue;
    }
    optionIndent = indent;
    const entry = /^([^=:]+)[=:](.*)$/.exec(raw);
    const key = entry?.[1].trim().replaceAll('-', '_');
    wanted = Boolean(
      entry &&
        ((section === 'options' && key === 'install_requires') ||
          section === 'options.extras_require')
    );
    const value = wanted && entry ? entry[2].trim() : '';
    if (value) lines.push(value);
  }
  return requirements(lines, site);
}

/** A list of string literals and commas from `start` (`[` or `(`); undefined when anything else is in it. */
function stringList(items: Token[], start: number): string[] | undefined {
  const stop = closing(items, start);
  if (stop < 0) return;
  const values: string[] = [];
  for (let i = start + 1; i < stop; i++) {
    if (items[i].kind === 'string') {
      if (items[i - 1].kind === 'string') values[values.length - 1] += items[i].value;
      else values.push(items[i].value);
    } else if (items[i].value !== ',') return;
  }
  return values;
}

/**
 * The literal `install_requires=[...]` and `extras_require={"name": [...]}` keyword arguments of `setup.py`: the file is
 * Python and is never run; a computed value is not read.
 */
function setupPy(content: string, site: { pl: Payload; file: string }): Dependency[] {
  // Every accepted callee below ends in the literal name setup. Avoid parsing
  // unrelated modules with this filename. Only the syntax tree can confirm a call.
  if (!content.includes('setup')) return [];
  const lines: string[] = [];
  // Lezer identifies the actual keyword arguments and excludes assignments and
  // computed expressions. Reuse the literal reader without importing setup.py.
  parser.parse(content).iterate({
    enter(cursor) {
      if (cursor.name !== 'ArgList' || cursor.node.parent?.name !== 'CallExpression') return;
      const call = cursor.node.prevSibling;
      if (!call || !/(?:^|\.)setup$/.test(content.slice(call.from, call.to))) return;
      for (let key = cursor.node.firstChild; key; key = key.nextSibling) {
        if (key.name !== 'VariableName' || key.nextSibling?.name !== 'AssignOp') continue;
        const value = key.nextSibling.nextSibling;
        if (!value) continue;
        const name = content.slice(key.from, key.to);
        if (
          name === 'install_requires' &&
          ['ArrayExpression', 'TupleExpression'].includes(value.name)
        ) {
          append(lines, stringList(tokens(content.slice(value.from, value.to), 'python'), 0) ?? []);
        } else if (name === 'extras_require' && value.name === 'DictionaryExpression') {
          for (let list = value.firstChild; list; list = list.nextSibling) {
            if (list.prevSibling?.name !== ':' || list.prevSibling.prevSibling?.name !== 'String')
              continue;
            if (['ArrayExpression', 'TupleExpression'].includes(list.name))
              append(
                lines,
                stringList(tokens(content.slice(list.from, list.to), 'python'), 0) ?? []
              );
          }
        }
      }
    },
  });
  return requirements(lines, site);
}

export function parseRequirementsTxt(
  content: string,
  { pl, file }: { pl: Payload; file: string }
): void {
  // As pip does (`break_args_options`), the options start at the first word with a dash. One of them can hold a key.
  const lines = content
    .replaceAll(/\\\r?\n/g, ' ')
    .split(/\r?\n/)
    .map((line) => before(line.trim(), /\s-/));
  pl.dependencies = requirements(lines, {
    pl,
    file,
    numbered: !content.includes('\\\n') && !content.includes('\\\r\n'),
  });
  pl.addDependencyTechs(
    pl.dependencies.map(([, name]) => name),
    { type: 'python', file: file }
  );
}

function parsePyproject(content: string, file: ProviderFile): false | Payload {
  let json: Record<string, unknown>;
  try {
    json = parseToml(content);
  } catch {
    l.warn('Failed to parse pyproject.toml', file.fp);
    return false;
  }

  const prj = isRecord(json.project) ? json.project : {};
  const build = json['build-system'];
  const tool = isRecord(json.tool) ? json.tool : {};
  const hasHatch = isRecord(tool.hatch);
  const hasPdm = isRecord(tool.pdm);
  const hasPoe = isRecord(tool.poe);
  const hasTaskipy = isRecord(tool.taskipy);
  const projectName = prj.name ?? (isRecord(tool.poetry) ? tool.poetry.name : undefined);
  const pl = new Payload({
    name: typeof projectName === 'string' && projectName ? projectName : null,
    folderPath: path.dirname(file.fp),
  });
  const groups: unknown[] = [prj.dependencies, isRecord(build) ? build.requires : undefined];
  // Hatch environments, PDM's development groups and uv's development list declare requirements as PEP 508 strings.
  const pdm = isRecord(tool.pdm) ? tool.pdm['dev-dependencies'] : undefined;
  for (const table of [prj['optional-dependencies'], json['dependency-groups'], pdm]) {
    if (isRecord(table)) append(groups, Object.values(table));
  }
  const envs = isRecord(tool.hatch) ? tool.hatch.envs : undefined;
  if (isRecord(envs)) {
    for (const env of Object.values(envs)) {
      if (isRecord(env)) groups.push(env.dependencies, env['extra-dependencies']);
    }
  }
  if (isRecord(tool.uv)) groups.push(tool.uv['dev-dependencies']);
  const local = uvLocalSources(json.tool);
  const dependencies = requirements(groups.filter((group) => Array.isArray(group)).flat(), {
    pl,
    file: file.fp,
    local,
  }).filter(([, name]) => !local.has(normalized(name)));
  const poetry = isRecord(json.tool) ? json.tool.poetry : undefined;
  if (isRecord(poetry)) {
    const tables: unknown[] = [poetry.dependencies, poetry['dev-dependencies']];
    if (isRecord(poetry.group)) {
      for (const group of Object.values(poetry.group))
        if (isRecord(group)) tables.push(group.dependencies);
    }
    for (const table of tables) {
      if (!isRecord(table)) continue;
      for (const [name, constraint] of Object.entries(table)) {
        if (name.toLowerCase() === 'python') continue;
        for (const entry of Array.isArray(constraint) ? constraint : [constraint]) {
          if (typeof entry === 'string') {
            dependencies.push(['python', name, entry]);
            pl.declare({ type: 'python', name, path: file.fp, version: entry });
          } else if (isRecord(entry) && !('path' in entry)) {
            pl.declare({
              type: 'python',
              name,
              path: file.fp,
              version: typeof entry.version === 'string' ? entry.version : undefined,
              ...(typeof entry.markers === 'string' && { marker: entry.markers }),
            });
            dependencies.push([
              'python',
              name,
              typeof entry.version === 'string' ? entry.version : 'latest',
            ]);
          }
        }
      }
    }
  }
  if (
    !isRecord(json.project) &&
    dependencies.length === 0 &&
    !hasHatch &&
    !hasPdm &&
    !hasPoe &&
    !hasTaskipy
  ) {
    return false;
  }
  if ('license' in prj) {
    const tmp = isRecord(prj.license) ? prj.license.text : prj.license;
    if (typeof tmp === 'string' && tmp) {
      const lic = detectLicense(tmp);
      if (lic !== false) {
        pl.addLicenses(lic);
      }
    }
  }

  pl.dependencies = [...new Map(dependencies.map((dep) => [JSON.stringify(dep), dep])).values()];
  pl.addDependencyTechs(
    pl.dependencies.map(([, name]) => name),
    { type: 'python', file: file.fp }
  );
  for (const [present, tech] of [
    [hasHatch, 'hatch'],
    [hasPdm, 'pdm'],
    [hasPoe, 'poethepoet'],
    [hasTaskipy, 'taskipy'],
  ] as const) {
    if (present) {
      pl.addTech(tech, {
        reason: ['matched file: pyproject.toml'],
        evidence: [{ kind: 'file', value: PROJECT, path: file.fp }],
      });
    }
  }
  return pl;
}
