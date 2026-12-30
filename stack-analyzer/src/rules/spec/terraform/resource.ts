import path from 'node:path';

import { loadHcl } from './hcl.js';
import { l } from '../../../common/log.js';
import { matchDependencies } from '../../../matchDependencies.js';
import { Payload } from '../../../payload/index.js';
import { listIndexed } from '../../../register.js';
import { isRecord } from '../packageManifest.js';

import type { ComponentMatcher } from '../../../types/rule.js';

export const terraformFile = /\.tf$/;
interface TerraformResource {
  resource: { name: string };
}

export const detectTerraformResource: ComponentMatcher = async (files, provider) => {
  const pls: Payload[] = [];
  for (const file of files) {
    if (!terraformFile.test(file.name)) {
      continue;
    }

    const content = await provider.open(file.fp, 500_000);
    if (!content || content.length > 500_000) {
      continue;
    }

    let json: TerraformResource;
    // Outside the try: a parser that cannot load must stop the run, not pass for a bad file.
    const { parse } = await loadHcl();
    try {
      json = (await parse(file.fp, content)) as TerraformResource;
    } catch {
      l.warn('Failed to parse HCL', file.fp);
      continue;
    }

    // HCL that parses is not yet a set of resources: `resource = null` parses too.
    if (!isRecord(json) || !isRecord(json.resource)) {
      continue;
    }

    const pl = new Payload({
      name: null,
      folderPath: path.dirname(file.fp),
    });

    // We only register docker service with image and that we know
    for (const name of Object.keys(json.resource)) {
      const matched = [...matchDependencies([name], 'terraform.resource')];
      if (matched.length === 0) {
        continue;
      }

      const tech = matched[0];

      pl.addChild(
        new Payload({
          name: listIndexed[tech[0]].name,
          folderPath: file.fp,
          tech: tech[0],
          parent: pl,
          dependencies: [['terraform.resource', name, 'unknown']],
          reason: tech[1][0],
          evidence: [{ kind: 'terraform', value: name, path: file.fp }],
        })
      );
    }

    pls.push(pl);
  }

  return pls.length > 0 ? pls : false;
};
