import { DockerfileParser, Run } from 'dockerfile-ast';

import { imageReference, imageRepository } from '../../../common/packageIdentity.js';
import { Payload } from '../../../payload/index.js';
import { shellInstalls } from '../shellInstalls.js';

import type { ComponentMatcher } from '../../../types/rule.js';

const dockerfile =
  /^(?:(?:Dockerfile|Containerfile)(?:\.[\w.-]+)?|[\w.-]+\.(?:Dockerfile|Containerfile))$/i;

export const detectDockerfile: ComponentMatcher = async (files, provider) => {
  const group = new Payload({ name: null, folderPath: new Set<string>() });
  for (const file of files) {
    if (
      file.type !== 'file' ||
      !dockerfile.test(file.name) ||
      file.name.toLowerCase().endsWith('.dockerignore')
    )
      continue;
    const content = await provider.open(file.fp);
    if (!content) continue;
    const parsed = DockerfileParser.parse(content);
    const instructions = parsed.getFROMs();
    if (instructions.length === 0) continue;

    const stages = new Set<string>();
    const images = new Set<string>();
    for (const from of instructions) {
      const reference = from.getImage();
      if (reference && !stages.has(reference.toLowerCase())) images.add(reference);
      const alias = from.getBuildStage();
      if (alias) stages.add(alias.toLowerCase());
    }

    const component = new Payload({ name: file.name, folderPath: file.fp });
    component.addTech('docker', {
      reason: [`FROM in ${file.name}`],
      evidence: [{ kind: 'file', value: file.name, path: file.fp }],
    });
    for (const step of parsed.getInstructions()) {
      if (!(step instanceof Run) || step.getOpeningBracket() || step.getHeredocs().length > 0)
        continue;
      const range = step.getArgumentsRange();
      const script = step.getRawArgumentsContent();
      if (range && script)
        await shellInstalls(component, { script, file: file.fp, line: range.start.line + 1 });
    }
    // The evidence names an image as the file writes it; the dependency, as the rules compare it.
    const declared: string[] = [];
    for (const reference of images) {
      const { name, version } = imageReference(reference);
      if (!name || name === 'scratch' || name.includes('$')) continue;
      component.dependencies.push(['docker', name, version]);
      component.declare({
        type: 'docker',
        name,
        path: file.fp,
        version: version === 'latest' ? undefined : version,
      });
      declared.push(imageRepository(reference));
    }
    component.addDependencyTechs(declared, { type: 'docker', file: file.fp });
    group.addChild(component);
    group.path.add(file.fp);
  }
  return group.childs.length > 0 ? group : false;
};
