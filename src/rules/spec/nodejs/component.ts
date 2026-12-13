import { l } from '../../../common/log.js';
import { Payload } from '../../../payload/index.js';
import { detectLicense } from '../licenses/index.js';
import { isRecord } from '../packageManifest.js';

import type { Analyser } from '../../../types/index.js';
import type { ComponentMatcher } from '../../../types/rule.js';

const FILES = new Set(['package.json']);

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
    } catch (err) {
      l.warn('Failed to parse package.json', file.fp, err);
      continue;
    }

    if (!isRecord(json)) continue;
    const deps = new Map<string, string>();
    for (const table of [
      json.peerDependencies,
      json.devDependencies,
      json.dependencies,
      json.optionalDependencies,
    ]) {
      if (!isRecord(table)) continue;
      for (const [key, version] of Object.entries(table)) {
        if (typeof version === 'string') deps.set(key, version);
      }
    }
    const name = typeof json.name === 'string' && json.name ? json.name : 'virtual';
    if (name === 'virtual' && deps.size === 0) continue;
    const declared: Analyser['dependencies'] = [];
    const pl = new Payload({ name, folderPath: file.fp, dependencies: declared });
    const external = new Set<string>();
    for (const [key, version] of deps) {
      declared.push(['npm', key, version]);
      const spec = version.trim();
      if (/^(?:file:|link:|workspace:|portal:|\.{1,2}[/\\]|[/\\]|[A-Za-z]:[/\\]|~\/)/i.test(spec))
        continue;
      if (spec.startsWith('npm:')) {
        const target = /^npm:((?:@[\w.-]+\/)?[\w.-]+)(?:@[^\s]*)?$/.exec(spec)?.[1];
        if (target) external.add(target);
      } else {
        external.add(key);
      }
      pl.declare({ type: 'npm', name: key, path: file.fp, version: spec });
    }

    pl.addDependencyTechs([...external], { type: 'npm', file: file.fp });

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
