import { YAMLMap, parse } from 'yaml';

import { l } from '../../../common/log.js';
import { imageReference, imageRepository } from '../../../common/packageIdentity.js';
import { matchDependencies } from '../../../matchDependencies.js';
import { Payload } from '../../../payload/index.js';
import { isRecord } from '../packageManifest.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { Tags } from 'yaml';

export const composeFile = /^(?:docker-)?compose(?:[._-].+)?\.ya?ml$/;

/**
 * Compose takes away what follows its `!reset` tag: an option, or a whole service. What follows `!override` is the value,
 * which the parser also gives for a tag it does not know.
 */
const customTags: Tags = [
  { tag: '!reset', resolve: () => null },
  { tag: '!reset', collection: 'map', resolve: () => new YAMLMap() },
];

export const detectDockerComponent: ComponentMatcher = async (files, provider) => {
  const components: Payload[] = [];
  for (const file of files) {
    if (file.type !== 'file' || !composeFile.test(file.name)) {
      continue;
    }

    const content = await provider.open(file.fp);
    if (!content) {
      continue;
    }

    let parsed: unknown;
    try {
      parsed = parse(content, { merge: true, logLevel: 'error', customTags });
    } catch {
      l.warn('Failed to parse Compose file', file.fp);
      continue;
    }
    if (!isRecord(parsed)) continue;
    const declared: Record<string, unknown> = isRecord(parsed.services) ? parsed.services : {};
    const services = Object.entries(declared).filter(
      (entry): entry is [string, Record<string, unknown>] => {
        const [, service] = entry;
        return (
          isRecord(service) &&
          ['image', 'build', 'extends', 'provider'].some((key) => Object.hasOwn(service, key))
        );
      }
    );
    // A file that only includes other Compose files (the top-level `include` of Compose 2.20) is Compose as well.
    const includes = Array.isArray(parsed.include) && parsed.include.length > 0;
    if (services.length === 0 && !includes) continue;
    const pl = new Payload({ name: null, folderPath: file.fp });
    const reason =
      services.length > 0 ? `Compose services in ${file.name}` : `Compose include in ${file.name}`;
    for (const tech of ['docker', 'docker-compose'] as const) {
      pl.addTech(tech, {
        reason: [reason],
        evidence: [{ kind: 'file', value: file.name, path: file.fp }],
      });
    }

    for (const [name, service] of services) {
      if (typeof service.image !== 'string' || !service.image.trim()) {
        continue;
      }

      const { name: imageName, version: imageVersion } = imageReference(service.image);
      if (!imageName || /[\s$]/.test(imageName)) {
        continue;
      }
      const matched = [...matchDependencies([imageName], 'docker').entries()];
      pl.declare({
        type: 'docker',
        name: imageName,
        path: file.fp,
        version: imageVersion === 'latest' ? undefined : imageVersion,
      });

      // No rule may know the image.
      const tech = matched.at(0);
      pl.addChild(
        new Payload({
          name:
            typeof service.container_name === 'string' && service.container_name
              ? service.container_name
              : name,
          folderPath: file.fp,
          tech: tech ? tech[0] : null,
          parent: pl,
          dependencies: [['docker', imageName, imageVersion || 'latest']],
          reason: tech ? tech[1] : `matched: ${imageName}`,
          evidence: [{ kind: 'image', value: imageRepository(service.image), path: file.fp }],
        })
      );
    }

    components.push(pl);
  }

  return components.length > 0 ? components : false;
};
