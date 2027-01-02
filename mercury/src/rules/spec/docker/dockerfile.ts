import { Arg, Copy, DockerfileParser, From, Keyword, Run } from 'dockerfile-ast';

import { detectLang } from '../../../common/languages.js';
import { imageReference, imageRepository } from '../../../common/packageIdentity.js';
import { dockerfileNames } from '../../../managerFiles.js';
import { Payload } from '../../../payload/index.js';
import { projectPath } from '../packageManifest.js';
import { shellInstalls } from '../shellInstalls.js';

import type { ComponentMatcher } from '../../../types/rule.js';
import type { Dockerfile, Instruction, Variable } from 'dockerfile-ast';

/**
 * Whether BuildKit takes the file (instructions' Parse and parseFrom): an ARG or a FROM comes first, and each FROM has an
 * image alone, or an image, AS and the name of a stage. The parser reads any text, such as the prose of a `Dockerfile.md`
 * or the imports of a `dockerfile.py`.
 */
function isDockerfile(parsed: Dockerfile): boolean {
  const [first] = parsed.getInstructions();
  return (
    (first instanceof Arg || first instanceof From) &&
    parsed.getFROMs().every((from) => {
      const words = from.getArguments().map((word) => word.getValue().toUpperCase());
      return words.length === 1 || (words.length === 3 && words[1] === 'AS');
    })
  );
}

/**
 * Whether the extension is that of a program, a text or data, as in `Dockerfile.md` and `dockerfile-copy.test.js`: what
 * BuildKit refuses there is a file about a Dockerfile. What Linguist calls markup can be the template of one.
 */
function isAboutOne(name: string): boolean {
  const language = detectLang(name);
  return language !== null && language.name !== 'Dockerfile' && language.type !== 'markup';
}

/** BuildKit refuses any other. The parser takes the first word of each line, such as a guide's below its first FROM. */
const KEYWORDS = new Set<string>(Object.values(Keyword));

/** No reference of an image is longer (distribution/reference): a chain of arguments can double at every line. */
const LONGEST = 1024;

/** The parser reads a value and its variables only inside an instruction. */
const argument = (text: string): Arg => DockerfileParser.parse(`ARG ${text}`).getARGs()[0];

/**
 * What BuildKit puts in place of a variable (shell/lex.go's processDollar). Undefined where only the build has the value,
 * and in the forms that take a shell to read: `${X%.*}`, `${X/a/b}`, `${X-w}`.
 */
function substitute(variable: Variable, values: ReadonlyMap<string, string>): string | undefined {
  const value = values.get(variable.getName());
  const word = variable.getSubstitutionParameter() ?? '';
  switch (variable.getModifier()) {
    case null:
    case '?': {
      return value;
    }
    case '-': {
      return value || expand(word, values);
    }
    case '+': {
      return value ? expand(word, values) : '';
    }
    default: {
      return undefined;
    }
  }
}

/** A word as BuildKit reads it: with the values of its variables, unless its quotes are single, and without its quotes. */
function expand(raw: string, values: ReadonlyMap<string, string>): string {
  if (raw.length > LONGEST) return raw;
  let expanded = raw;
  const offset = 'ARG _='.length;
  const variables = raw.startsWith("'") ? [] : argument(`_=${raw}`).getVariables();
  for (const variable of variables.reverse()) {
    const { start, end } = variable.getRange();
    const from = start.character - offset;
    const to = end.character - offset;
    // The parser closes `${X:-${Y}}` at the first brace, which is that of `${Y}`: the value of `${Y}` takes its place, and
    // the word is read again. What has no value leaves a `$` that makes no name with the text after it. Single quotes and
    // a backslash keep `${Y}` as text.
    const inner = raw.slice(from, to).lastIndexOf('${') + from;
    if (inner > from && raw[inner - 1] !== '\\' && !raw.slice(from, inner).includes("'")) {
      const value = expand(raw.slice(inner, to), values).replaceAll(/\$\{?|\}/g, (mark) =>
        mark === '}' ? '' : '$.'
      );
      const flat = raw.slice(0, inner) + value + raw.slice(to);
      return flat.length > LONGEST ? raw : expand(flat, values);
    }
    // A variable without a value stays by its name alone: what a form of the shell adds to it (`${PLATFORM/\//-}`) can
    // hold a slash, which is not in the path of the image.
    const value = substitute(variable, values) ?? `\${${/^\w*/.exec(variable.getName())?.[0]}}`;
    expanded = expanded.slice(0, from) + value + expanded.slice(to);
    if (expanded.length > LONGEST) return raw;
  }
  return argument(`_=${expanded}`).getProperty()?.getValue() ?? expanded;
}

/** The arguments above the first FROM, each with the values of the ones before it (dockerfile2llb's buildMetaArgs). */
function defaults(parsed: Dockerfile): Map<string, string> {
  const values = new Map<string, string>();
  for (const declared of parsed.getInitialARGs().flatMap((line) => line.getPropertyArguments())) {
    const property = argument(declared.getValue()).getProperty();
    const value = property?.getUnescapedValue();
    // An argument without a default keeps the value it had.
    if (property && typeof value === 'string')
      values.set(property.getName(), expand(value, values));
  }
  return values;
}

/**
 * What a COPY and each mount of a RUN read from. BuildKit takes a flag up to a space outside its quotes, then drops the
 * quotes (parser's extractBuilderFlags). The parser does so for the words of an ARG alone: its flags end at any space, and
 * an option keeps the quote in its name. No image and no stage has a quote in its own.
 */
function origins(step: Instruction): string[] {
  if (!(step instanceof Copy || step instanceof Run) || step.getFlags().length === 0) return [];
  const words = argument(step.toString().slice(step.getKeyword().length)).getPropertyArguments();
  const end = words.findIndex((word) => !word.getValue().startsWith('--'));
  return words.slice(0, end === -1 ? words.length : end).flatMap((word) => {
    const flag = word.getValue().replaceAll(/["']/g, '');
    const fields = flag.replace(/^--(?:mount=)?/, '').split(',');
    return fields.flatMap((field) => /^from=(.*)$/i.exec(field)?.[1] ?? []);
  });
}

export const detectDockerfile: ComponentMatcher = async (files, provider) => {
  const group = new Payload({ name: null, folderPath: new Set<string>() });
  for (const file of files) {
    if (file.type !== 'file' || !dockerfileNames.some((name) => name.test(file.name))) continue;
    const content = await provider.open(file.fp);
    if (!content) continue;
    const parsed = DockerfileParser.parse(content);
    const instructions = parsed.getInstructions();
    if (instructions.length === 0) continue;
    const about = isAboutOne(file.name);
    if (
      !isDockerfile(parsed) ||
      (about && !instructions.every((step) => KEYWORDS.has(step.getKeyword())))
    ) {
      if (!about) group.refuse(projectPath(provider.basePath, file.fp));
      continue;
    }
    const froms = parsed.getFROMs();
    if (froms.length === 0) continue;

    const stages = new Set<string>();
    // Each image with the instruction that names it, where no FROM does: the build only takes files from that one.
    const images = new Map<string, string | undefined>();
    const values = defaults(parsed);
    for (const from of froms) {
      const reference = expand(from.getImage() ?? '', values);
      if (reference && !stages.has(reference.toLowerCase())) images.set(reference, undefined);
      const alias = from.getBuildStage();
      if (alias) stages.add(alias.toLowerCase());
    }
    // BuildKit takes `from` for a stage, also one further down, and then for an image (dockerfile2llb's toCommand and
    // detectRunMount). A number is a stage's position, and a variable there stops the build.
    for (const step of instructions) {
      for (const reference of origins(step)) {
        if (stages.has(reference.toLowerCase()) || /^\d*$|\$/.test(reference)) continue;
        if (!images.has(reference)) images.set(reference, step.getKeyword());
      }
    }

    const component = new Payload({ name: file.name, folderPath: file.fp });
    component.addTech('docker', {
      reason: [`FROM in ${file.name}`],
      evidence: [{ kind: 'file', value: file.name, path: file.fp }],
    });
    for (const step of instructions) {
      if (!(step instanceof Run) || step.getOpeningBracket() || step.getHeredocs().length > 0)
        continue;
      const range = step.getArgumentsRange();
      const script = step.getRawArgumentsContent();
      if (range && script)
        await shellInstalls(component, { script, file: file.fp, line: range.start.line + 1 });
    }
    // The evidence names an image as the file writes it; the dependency, as the rules compare it.
    const bases: string[] = [];
    const sources: string[] = [];
    for (const [reference, section] of images) {
      const { name, version } = imageReference(reference);
      // No image has a variable or the placeholder of a template in its name.
      if (!name || name === 'scratch' || /[^\w.:/[\]-]/.test(name)) continue;
      (section ? sources : bases).push(imageRepository(reference));
      // `docker.io/library/node` is the `node` of an earlier line.
      if (component.dependencies.some((known) => known[1] === name && known[2] === version))
        continue;
      component.dependencies.push(['docker', name, version]);
      component.declare({
        type: 'docker',
        name,
        path: file.fp,
        version: version === 'latest' ? undefined : version,
        group: section,
      });
    }
    component.addDependencyTechs(bases, { type: 'docker', file: file.fp });
    component.addDependencyTechs(sources, { type: 'docker', file: file.fp, runs: false });
    group.addChild(component);
    group.path.add(file.fp);
  }
  return group;
};
