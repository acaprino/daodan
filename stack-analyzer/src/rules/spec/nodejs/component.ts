import { resolve } from 'npm-package-arg';

import { l } from '../../../common/log.js';
import { Payload } from '../../../payload/index.js';
import { detectLicense } from '../licenses/index.js';
import { isRecord } from '../packageManifest.js';

import type { Analyser } from '../../../types/index.js';
import type { ComponentMatcher } from '../../../types/rule.js';

const FILES = new Set(['package.json']);
const isAlias = (spec: string): boolean => spec.toLowerCase().startsWith('npm:');

/** Only registry names and constraints can cross the evidence boundary. */
export function npmAlias(key: string, spec: string): { name: string; version: string } | null {
  try {
    const request = resolve(key, spec);
    if (request.type !== 'alias') return null;
    const { name, fetchSpec } = request.subSpec;
    return name && fetchSpec ? { name, version: fetchSpec } : null;
  } catch {
    // npm's error can include the original request, including credentials.
    return null;
  }
}

function has(table: unknown, key: string): boolean {
  return isRecord(table) && typeof table[key] === 'string';
}

export const detectNodeComponent: ComponentMatcher = async (files, provider) => {
  for (const file of files) {
    if (!FILES.has(file.name)) {
      continue;
    }

    const content = await provider.open(file.fp);
    if (!content) {
      continue;
    }

    let json: unknown;
    try {
      json = JSON.parse(content);
    } catch {
      l.warn('Failed to parse package.json', file.fp);
      continue;
    }

    if (!isRecord(json)) continue;
    const name = typeof json.name === 'string' && json.name ? json.name : null;
    const hasWireit = isRecord(json.wireit);
    const declared: Analyser['dependencies'] = [];
    const pl = new Payload({ name, folderPath: file.fp, dependencies: declared });
    const external = new Set<string>();
    const groups = ['peerDependencies', 'devDependencies', 'dependencies', 'optionalDependencies'];
    for (const group of groups) {
      const table = json[group];
      if (!isRecord(table)) continue;
      for (const [key, version] of Object.entries(table)) {
        if (typeof version !== 'string') continue;
        // optionalDependencies overrides the same runtime key. A peer and a
        // development dependency still describe two distinct requirements.
        if (group === 'dependencies' && has(json.optionalDependencies, key)) continue;
        declared.push(['npm', key, version]);
        const spec = version.trim();
        if (isAlias(spec)) {
          const target = npmAlias(key, spec);
          if (target) {
            external.add(target.name);
            pl.declare({ type: 'npm', ...target, alias: key, path: file.fp, group });
          }
          continue;
        }
        if (/^(?:file:|link:|workspace:|portal:|\.{1,2}[/\\]|[/\\]|[A-Za-z]:[/\\]|~\/)/i.test(spec))
          continue;
        external.add(key);
        const repeated = groups.some((other) => other !== group && has(json[other], key));
        pl.declare({
          type: 'npm',
          name: key,
          path: file.fp,
          version: spec,
          ...(repeated && { group }),
        });
      }
    }
    if (name === null && declared.length === 0 && !hasWireit) continue;

    pl.addDependencyTechs([...external], { type: 'npm', file: file.fp });
    if (hasWireit) {
      pl.addTech('wireit', {
        reason: ['matched file: package.json'],
        evidence: [{ kind: 'file', value: 'package.json', path: file.fp }],
      });
    }

    if (typeof json.license === 'string' && json.license !== '') {
      const lic = detectLicense(json.license);
      if (lic !== false) {
        pl.addLicenses(lic);
      }
    }

    return pl;
  }

  return false;
};
