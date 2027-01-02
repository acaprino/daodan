import { Copy, DockerfileParser, Run } from 'dockerfile-ast';

import { imageReference, imageRepository } from '../../../common/packageIdentity.js';
import { Payload } from '../../../payload/index.js';
import { shellInstalls } from '../shellInstalls.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { Dockerfile, Instruction } from 'dockerfile-ast';

/** A name can go on without an extension (`Dockerfile-prod`). `dockerfile-copy.test.js` is only a file about one. */
export const dockerfile =
  /^(?!.*\.dockerignore$)(?:(?:Dockerfile|Containerfile)(?:[\w-]*|\.[\w.-]+)|[\w.-]+\.(?:Dockerfile|Containerfile))$/i;

/** The parser finds the variables of a word only inside an instruction. */
const WORD = 'ARG _=';

/** The defaults of the arguments above the first FROM, which a plain build gives to the variables of a base image. */
function defaults(parsed: Dockerfile): Map<string, string> {
  const values = new Map<string, string>();
  for (const line of parsed.getInitialARGs()) {
    const property = line.getProperty();
    const value = property?.getValue();
    if (property && value) values.set(property.getName(), value);
  }
  return values;
}

/** `word` with the values of its variables. */
function expand(word: string, values: ReadonlyMap<string, string>): string {
  let expanded = word;
  const [line] = DockerfileParser.parse(WORD + word).getARGs();
  for (const variable of line.getVariables().reverse()) {
    // `${NAME:+word}` asks for the word, not for the value: it stays as written.
    if (variable.getModifier() === '+') continue;
    const value = values.get(variable.getName());
    // A default that names another argument is not a value. A variable without one stays by its name alone: what a form
    // of the shell adds to it (`${PLATFORM/\//-}`) can hold a slash, which is not in the path of the image.
    const given =
      value === undefined || value.includes('$')
        ? `\${${/^\w*/.exec(variable.getName())?.[0]}}`
        : value;
    const { start, end } = variable.getRange();
    expanded =
      expanded.slice(0, start.character - WORD.length) +
      given +
      expanded.slice(end.character - WORD.length);
  }
  return expanded;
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
    const values = defaults(parsed);
    for (const from of instructions) {
      const reference = expand(from.getImage() ?? '', values);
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
