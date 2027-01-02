import { Copy, DockerfileParser, Run } from 'dockerfile-ast';

import { imageReference, imageRepository } from '../../../common/packageIdentity.js';
import { Payload } from '../../../payload/index.js';
import { shellInstalls } from '../shellInstalls.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { From, Instruction } from 'dockerfile-ast';

/** A name can go on without an extension (`Dockerfile-prod`). `dockerfile-copy.test.js` is only a file about one. */
export const dockerfile =
  /^(?!.*\.dockerignore$)(?:(?:Dockerfile|Containerfile)(?:[\w-]*|\.[\w.-]+)|[\w.-]+\.(?:Dockerfile|Containerfile))$/i;

/** The image a plain build starts from: the defaults of the arguments above the first FROM give its variables. */
function base(from: From): null | string | undefined {
  // The parser writes the value also where `${NAME:+word}` asks for the word. That reference stays as written.
  return from.getVariables().some((variable) => variable.getModifier() === '+')
    ? from.getImage()
    : from.getExpandedArguments()[0]?.getValue();
}

/** What a COPY and each mount of a RUN read from. The parser's getFromFlag ignores a COPY with another flag. */
function origins(step: Instruction): string[] {
  if (!(step instanceof Copy || step instanceof Run)) return [];
  return step.getFlags().flatMap((flag) => {
    const from = flag.getName() === 'mount' ? flag.getOption('from') : flag;
    return from?.getName() === 'from' ? (from.getValue() ?? []) : [];
  });
}

export const detectDockerfile: ComponentMatcher = async (files, provider) => {
  const group = new Payload({ name: null, folderPath: new Set<string>() });
  for (const file of files) {
    if (file.type !== 'file' || !dockerfile.test(file.name)) continue;
    const content = await provider.open(file.fp);
    if (!content) continue;
    const parsed = DockerfileParser.parse(content);
    const instructions = parsed.getFROMs();
    if (instructions.length === 0) continue;

    const stages = new Set<string>();
    const images = new Set<string>();
    for (const from of instructions) {
      const reference = base(from);
      if (reference && !stages.has(reference.toLowerCase())) images.add(reference);
      const alias = from.getBuildStage();
      if (alias) stages.add(alias.toLowerCase());
    }
    // BuildKit takes one or three arguments after FROM (instructions' parseFrom). A line with others belongs to a
    // template, so the name of its stage is not known here and a copy from it would read as an image.
    const whole = instructions.every((from) => [1, 3].includes(from.getArguments().length));
    const steps = whole ? parsed.getInstructions() : [];
    // BuildKit takes `from` for a stage, also one further down, and then for an image (dockerfile2llb's toCommand and
    // detectRunMount). A number is a stage's position, and a variable there stops the build.
    for (const reference of steps.flatMap((step) => origins(step))) {
      if (!stages.has(reference.toLowerCase()) && !/^\d*$|\$/.test(reference))
        images.add(reference);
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
      // No image has a variable or the placeholder of a template in its name.
      if (!name || name === 'scratch' || /[^\w.:/[\]-]/.test(name)) continue;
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
