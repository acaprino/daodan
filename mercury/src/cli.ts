#!/usr/bin/env node

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { Command } from 'commander';
import figureSet from 'figures';
import kleur from 'kleur';
import ora from 'ora';

import { analyser, parseDeclarations } from './analyser/index.js';
import { catalogue, patternOf } from './catalogue.js';
import { l } from './common/log.js';
import { writeAtomically } from './common/write.js';
import { Inventory } from './inventory.js';
import { managerCatalogue } from './managerFiles.js';
import { flatten } from './payload/helpers.js';
import { FSProvider } from './provider/fs.js';
import { readerInputs } from './readerInputs.js';
import { registeredRules } from './register.js';
import { npmAlias } from './rules/spec/nodejs/component.js';

import type { AnalyserJson, Declaration, HostGap, HostHint, Lockfile } from './types/index.js';

import './autoload.js';

/** The room of all the lockfiles in the output. One that does not fit is a gap, so that Daodan can still read the rest. */
const LOCKFILE_ROOM = { packages: 100_000, bytes: 8 * 1024 * 1024 };

// Typed explicitly: TypeScript only narrows after a `never` call such as program.error() on an annotated name.
const program: Command = new Command();

// Evidence fields hold identifiers and constraints. A malformed manifest can put a URL even in a package name.
function hasNoURL(item: object): boolean {
  return !Object.values(item).some(
    (value: unknown) => typeof value === 'string' && value.includes('://')
  );
}

// JSON syntax errors include excerpts from the input.
function inputError(err: unknown): string {
  if (err instanceof SyntaxError) return 'Invalid JSON';
  if (err instanceof Error && !err.message.includes('://')) return err.message;
  return 'Invalid input';
}

/** Project every component before serialization. Legacy dependency tuples can contain private URLs. */
function findings({ evidence, declarations, mentions = [], childs }: AnalyserJson): object {
  return {
    evidence: evidence.filter((item) => hasNoURL(item)),
    declarations: declarations?.filter((item) => hasNoURL(item)),
    mentions,
    childs: childs.map((child) => findings(child)),
  };
}

/** Splits a comma-separated option value. Entries are trimmed and empty ones dropped, so `""` is an empty list. */
function parseList(value: string): string[] {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter((item) => item !== '');
}

/** The folders to skip and the paths to leave out, as the two options and the perimeter file both give them. */
interface Perimeter {
  skipDirs?: string[];
  ignore: string[];
}

/**
 * What is wrong with the entries of a perimeter, or `undefined`. One check for the options and for the file;
 * `names` says how the caller wrote the two lists, so that the message speaks of what the person typed.
 */
function perimeterProblem(
  perimeter: Perimeter,
  names: { skipDirs: string; ignore: string }
): string | undefined {
  const notAName = perimeter.skipDirs?.find((entry) => /[\\/]/.test(entry));
  if (notAName !== undefined) {
    return `${names.skipDirs} takes folder names, not paths: "${notAName}" (to leave out one path, use ${names.ignore})`;
  }
  // `C:foo` is relative to the current folder of drive C, not to the project: refused like `C:\foo`.
  const outside = perimeter.ignore.find(
    (entry) => /^[A-Za-z]:/.test(entry) || entry.split(/[\\/]/).includes('..')
  );
  if (outside !== undefined) {
    return `${names.ignore} takes paths inside the project, relative to its root: "${outside}" is not one`;
  }
  return undefined;
}

/** The perimeter that a parsed JSON value holds. Throws when it is not `{"skipDirs": [names], "ignore": [paths]}`, each key optional. */
function parsePerimeter(value: unknown): Perimeter {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    throw new Error('the perimeter must be an object, {"skipDirs": [names], "ignore": [paths]}');
  }
  const keys = Object.keys(value);
  const unknown = keys.find((key) => key !== 'skipDirs' && key !== 'ignore');
  if (unknown !== undefined)
    throw new Error(`unknown key "${unknown}" (the keys are "skipDirs" and "ignore")`);
  const { skipDirs, ignore } = value as Record<string, unknown>;
  for (const [key, list] of Object.entries({ skipDirs, ignore })) {
    if (
      list !== undefined &&
      !(Array.isArray(list) && list.every((entry) => typeof entry === 'string'))
    ) {
      throw new Error(`"${key}" must be an array of strings`);
    }
  }
  return {
    skipDirs: skipDirs as string[] | undefined,
    ignore: (ignore as string[] | undefined) ?? [],
  };
}

const filename = fileURLToPath(import.meta.url);
const dirname = path.dirname(filename);
// eslint-disable-next-line unicorn/no-await-expression-member
const pkg = JSON.parse((await fs.readFile(path.join(dirname, './../package.json'))).toString()) as {
  name: string;
  version: string;
};

/**
 * Writes the message to stderr, so that a caller reading stdout does not take it for progress, and exits with 1.
 * Not through `l`: a silent LOG_LEVEL must not hide why the CLI failed.
 */
function fail(...message: string[]): never {
  process.stderr.write(`${[kleur.bold().red(figureSet.cross), ...message].join(' ')}\n`);
  process.exit(1);
}

/** The options an analysis takes, by the name commander gives them and the way a person types them. */
const analysisOptions = {
  npmAliases: '--npm-aliases',
  output: '--output',
  flat: '--flat',
  evidenceOnly: '--evidence-only',
  declarations: '--declarations',
  skipDirs: '--skip-dirs',
  ignore: '--ignore',
  perimeter: '--perimeter',
};

program
  .name(pkg.name)
  .description('CLI to extract metadata from repository')
  .argument('[path]', 'repository to analyze, omitted for standalone exports and --npm-aliases')
  .option('--inventory <FILE>', 'write the rules and reader file selectors without a project')
  .option('--npm-aliases <FILE>', 'parse [name, spec] pairs without scanning a project')
  .option(
    '--catalogue <FILE>',
    'write the catalogue of the rules as JSON to a file and analyse nothing; stands alone, with no path and no other option'
  )
  .option('-o, --output <FILENAME>', 'output json to a file', 'output.json')
  .option('--flat', 'flatten the output', false)
  .option(
    '--evidence-only',
    'write evidence, declarations, host mentions, gaps and the releases of the lockfiles only',
    false
  )
  .option(
    '--declarations <FILE>',
    'JSON file with an array of declarations that other tools already read'
  )
  .option(
    '--skip-dirs <NAMES>',
    'comma-separated folder names to skip at any depth, instead of the default list ("" skips none)'
  )
  .option(
    '--ignore <PATHS>',
    'comma-separated paths, relative to the root, to leave out with everything below them'
  )
  .option(
    '--perimeter <FILE>',
    'JSON file {"skipDirs": [names], "ignore": [paths]} that gives the two lists; not with --skip-dirs or --ignore'
  )
  .version(pkg.version)
  .action(
    async (
      arg: string | undefined,
      options: {
        catalogue?: string;
        inventory?: string;
        npmAliases?: string;
        output?: string;
        flat: boolean;
        evidenceOnly: boolean;
        declarations?: string;
        skipDirs?: string;
        ignore?: string;
        perimeter?: string;
      }
    ) => {
      const pathAtExecution = process.cwd();

      l.debug('Version', pkg.version);

      if (options.catalogue !== undefined || options.inventory !== undefined) {
        const flag = options.inventory === undefined ? '--catalogue' : '--inventory';
        // `--output` has a default value, so what counts is whether it was typed, not whether it has a value.
        const given = [
          ...(arg === undefined ? [] : ['the project']),
          ...(options.inventory !== undefined && options.catalogue !== undefined
            ? ['--catalogue']
            : []),
          ...Object.entries(analysisOptions)
            .filter(([name]) => program.getOptionValueSource(name) === 'cli')
            .map(([, option]) => option),
        ];
        if (given.length > 0) {
          fail(
            `${flag} stands alone and analyses nothing: it cannot be combined with ${given.join(', ')}`
          );
        }
        const target = options.inventory ?? options.catalogue;

        if (!target) fail(`${flag} needs a file name`);
        const file = path.resolve(pathAtExecution, target);
        const entries = catalogue(registeredRules);
        const data = options.inventory
          ? {
              version: pkg.version,
              rules: entries,
              readers: readerInputs(registeredRules),
              managers: managerCatalogue.map(({ id, categories, automatic, files }) => ({
                id,
                categories,
                automatic,
                candidates: files.map((item) =>
                  typeof item === 'string' ? item : patternOf(item)
                ),
              })),
            }
          : entries;

        try {
          await writeAtomically(file, JSON.stringify(data, undefined, 2));
        } catch (err) {
          fail(`Catalogue "${file}":`, (err as Error).message);
        }
        l.log('Catalogue', kleur.green(file), `(${entries.length} rules)`);
        return;
      }

      if (!options.output) fail('--output needs a file name');
      const outputFile = path.resolve(pathAtExecution, options.output);
      if (options.npmAliases !== undefined) {
        if (
          arg !== undefined ||
          Object.keys(analysisOptions).some(
            (key) =>
              key !== 'output' &&
              key !== 'npmAliases' &&
              program.getOptionValueSource(key) === 'cli'
          )
        )
          fail('--npm-aliases accepts only --output');
        if (!options.npmAliases) fail('--npm-aliases needs a file name');
        const aliasesFile = path.resolve(pathAtExecution, options.npmAliases);
        try {
          const raw = await fs.readFile(aliasesFile, 'utf8');
          const input: unknown = JSON.parse(raw.replace(/^\uFEFF/, ''));
          if (!Array.isArray(input)) fail('Expected npm alias pairs');
          const targets = input.map((pair: unknown) => {
            if (
              !Array.isArray(pair) ||
              pair.length !== 2 ||
              typeof pair[0] !== 'string' ||
              typeof pair[1] !== 'string'
            )
              fail('Invalid npm alias pair');
            return npmAlias(pair[0], pair[1]);
          });
          await writeAtomically(outputFile, JSON.stringify(targets));
        } catch (err) {
          fail('Could not read npm aliases or write their targets:', inputError(err));
        }
        return;
      }

      if (arg === undefined)
        program.error("error: missing required argument 'path'", {
          code: 'commander.missingArgument',
        });
      // Resolved once, so that a trailing separator or a `..` does not change what the provider and the output call the root.
      const root = path.resolve(pathAtExecution, arg);

      try {
        const stat = await fs.stat(root);
        if (!stat.isDirectory()) {
          fail(`Path "${root}" is not a folder`);
        }
      } catch {
        fail(`Path "${root}" does not exist`);
      }

      l.log(kleur.bold().magenta(figureSet.triangleRight), 'Path', kleur.cyan(root));

      // Everything below is checked before anything is analysed, so a bad option never leaves an output behind.
      if (
        options.perimeter !== undefined &&
        (options.skipDirs !== undefined || options.ignore !== undefined)
      ) {
        fail(
          '--perimeter cannot be combined with --skip-dirs or --ignore: give the two lists in the file'
        );
      }

      // The perimeter comes from the two options or from the file, and either way its entries get the same check.
      let perimeter: Perimeter;
      let label = '';
      let names = { skipDirs: '--skip-dirs', ignore: '--ignore' };
      if (options.perimeter === undefined) {
        perimeter = {
          skipDirs: options.skipDirs === undefined ? undefined : parseList(options.skipDirs),
          ignore: options.ignore === undefined ? [] : parseList(options.ignore),
        };
      } else {
        const perimeterFile = path.resolve(pathAtExecution, options.perimeter);
        label = `Perimeter "${perimeterFile}": `;
        names = { skipDirs: '"skipDirs"', ignore: '"ignore"' };
        try {
          // A byte order mark, which some editors put first, is not part of the JSON.
          const raw = await fs.readFile(perimeterFile, 'utf8');
          const text = raw.replace(/^\uFEFF/, '');
          perimeter = parsePerimeter(JSON.parse(text));
        } catch (err) {
          fail(label + inputError(err));
        }
      }
      const problem = perimeterProblem(perimeter, names);
      if (problem !== undefined) {
        fail(label + inputError(new Error(problem)));
      }

      // Checked now, so that a wrong folder does not cost a whole analysis.
      const outputFolder = await fs.stat(path.dirname(outputFile)).catch(() => null);
      if (!outputFolder?.isDirectory())
        fail(`Output "${outputFile}": the folder ${path.dirname(outputFile)} does not exist`);

      let declarations: Declaration[] | undefined;
      if (options.declarations !== undefined) {
        const declarationsFile = path.resolve(pathAtExecution, options.declarations);
        try {
          // A byte order mark, which some editors put first, is not part of the JSON.
          const raw = await fs.readFile(declarationsFile, 'utf8');
          const text = raw.replace(/^\uFEFF/, '');
          declarations = parseDeclarations(JSON.parse(text));
        } catch (err) {
          fail(`Declarations "${declarationsFile}":`, inputError(err));
        }
      }

      const spinner = ora(`Analysing`).start();

      const provider = new FSProvider({
        path: root,
        ignorePaths: perimeter.ignore,
        skipDirs: perimeter.skipDirs,
      });
      const hostGaps: HostGap[] = [];
      const hostHints: HostHint[] = [];
      const lockfiles: Lockfile[] = [];
      const room = { ...LOCKFILE_ROOM };
      const inventory = options.evidenceOnly ? new Inventory() : undefined;
      const res = await analyser({
        inventory,
        provider,
        declarations,
        onHostGap: (gap) => hostGaps.push(gap),
        onHostHint: options.evidenceOnly ? (hint) => hostHints.push(hint) : undefined,
        onLockfile: options.evidenceOnly
          ? (lockfile) => {
              const { length } = lockfile.packages;
              const bytes = Buffer.byteLength(JSON.stringify(lockfile));
              const fits = length <= room.packages && bytes <= room.bytes;
              if (fits) {
                room.packages -= length;
                room.bytes -= bytes;
              }
              lockfiles.push(
                fits ? lockfile : { path: lockfile.path, packages: [], reason: 'too-large' }
              );
            }
          : undefined,
      }).catch((err: unknown) =>
        fail('Analysis failed while reading project data:', inputError(err))
      );
      spinner.succeed('Analysed');

      const output = options.flat ? flatten(res, { merge: true }) : res;
      try {
        // The base the provider writes its paths with, which is what has to come off them.
        const json = output.toJson(provider.basePath, true);
        await writeAtomically(
          outputFile,
          options.evidenceOnly
            ? JSON.stringify({
                ...findings(json),
                hostGaps,
                ...inventory,
                ...(hostHints.length > 0 && { hostHints }),
                ...(lockfiles.length > 0 && { lockfiles }),
              })
            : JSON.stringify(json, undefined, 2)
        );
      } catch (err) {
        fail(`Output "${outputFile}":`, (err as Error).message);
      }
      l.log('');
      l.log('Output', kleur.green(outputFile));
    }
  );

program.parse(process.argv);
