// Runs inside the container, as Node starts: how many of the test files of Vitest, Jest or Node's own runner, or of the
// tests of Playwright, have ended, for whoever started the project's command (`tool_progress`).
//
//   DAODAN_PROGRESS=<file> NODE_OPTIONS="--require <this file>" npm test  ->  `files 3 5` in the file, empty at the end
//
// Each of the four tells a reporter, and an option of its command line names one. The command is the project's (`npm
// test`), so the option goes in here, in the process that runs the tool: this file is the preload and the reporter.
// Then the variable and this preload go away, so that what the tool starts counts nothing, and the option too once the
// tool has read it: a test finds the command line the project wrote.
//
// - Vitest (vitest.dev/guide/reporters) and Jest (jestjs.io/docs/configuration, «reporters»): the option takes the
//   place of the reporters of the project's configuration, so it names those again (`beside`). They know from the start
//   how many files they run, never how many tests.
// - Playwright (playwright.dev/docs/test-reporters): the option adds to the reporters there are.
// - Node (nodejs.org/api/test.html, «Test reporters»): it has read its options when this file comes, so the process starts
//   over with one more.
//
// CPU and memory: it counts none and sizes nothing. One short write to a file as each test or file ends.
'use strict';
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const { Transform } = require('stream');
const { isatty } = require('tty');
const { pathToFileURL } = require('url');

const { openSync, writeSync, closeSync, constants } = fs;   // a test may replace them
const KEPT = Symbol.for('daodan-progress');   // a tool can load this file again, as a module of its own
const quiet = work => { try { work(); } catch (error) { /* how far the tests are is never a reason to stop them */ } };

const ended = new Set();
let unit, total;

function say(line) {
  const file = openSync(global[KEPT].file, constants.O_WRONLY | constants.O_APPEND);
  try { writeSync(file, `${line}\n`); } finally { closeSync(file); }
}
const count = () => { if (total) say(`${unit} ${Math.min(ended.size, total)} ${total}`); };
const start = (of, all) => { [unit, total] = [of, all]; ended.clear(); count(); };
const end = one => { ended.add(one); count(); };   // by what it is: Playwright ends a test once for each try
const stop = () => say('');   // no count any more: the command can go on with something else

const HOOKS = {
  // vitest.dev/api/advanced/reporters
  onTestRunStart: files => start('files', files.length),
  onTestModuleEnd: file => end(file.id),
  onTestRunEnd: stop,
  // the interface that Jest's page names, packages/jest-reporters/src/types.ts of jestjs/jest
  onRunStart: results => start('files', results.numTotalTestSuites),
  onTestResult: end,
  onRunComplete: stop,
  // playwright.dev/docs/api/class-reporter
  onBegin: (config, suite) => start('tests', suite.allTests().length),
  onTestEnd: test => end(test.id),
  onEnd: stop,
};

class Reporter {
  constructor() { quiet(() => { process.argv = process.argv.filter(word => !global[KEPT].added.includes(word)); }); }
  printsToStdio() { return false; }   // where none of the project's reporters prints, Playwright adds one that does
}
for (const [name, hook] of Object.entries(HOOKS)) Reporter.prototype[name] = (...given) => quiet(() => hook(...given));

// Node gives its reporters a stream of events («Class: TestsStream»). A file is a test too, named by its path, and all of
// them are in the queue before the first event of a test they hold.
class Files extends Transform {
  constructor() {
    super({ writableObjectMode: true });
    this.all = new Set();
  }
  _transform({ type, data }, encoding, next) {
    quiet(() => {
      const file = path.resolve(`${data.name}`) === data.file, over = type === 'test:complete';
      if (type === 'test:enqueue' && file) this.all.add(data.file);
      if (!total && (over || !file)) start('files', this.all.size);
      if (over && file) end(data.file);
    });
    next();
  }
  _flush(next) {
    quiet(stop);
    next();
  }
}
const FILES = `--test-reporter=${__filename}`;
module.exports = process.execArgv.includes(FILES) ? Files : Reporter;

// What a command of the tool answers, as the project would run it. The recorder of the calls (`javascript_record.js`)
// keeps out of it.
const ask = words => execFileSync(process.execPath, words,
  { env: { ...process.env, DYN_ROOT: '' }, stdio: ['ignore', 'pipe', 'ignore'], encoding: 'utf8', timeout: 30000 });
// The object at the end of such an answer: before it there is what the project's configuration prints as it loads.
const object = answer => JSON.parse(answer.slice(answer.lastIndexOf('\n{\n') + 1));

// This reporter beside those of the command line or, where it has none, beside those that the tool reads in the
// configuration. The option takes a name alone, so with one that has options, or no name that holds from any folder,
// nothing is added: the project keeps its reporters and there is no count.
function beside(option, words, configured) {
  const given = words.some(word => word === option || word.startsWith(`${option}=`));
  const others = given ? [] : configured();
  const named = ([name, options]) => typeof name === 'string' && name[0] !== '.' && !Object.keys(options || {}).length;
  if (!others.every(one => Array.isArray(one) && named(one))) return [];
  return [...others.map(([name]) => name), __filename].map(name => `${option}=${name}`);
}

// What each tool's command line gets: nothing where the installed version would not tell this reporter how far it is.
const ADDED = {
  // Its programs name the event from 3.0. vitest.dev/guide/advanced has the two functions, `vitestConfig` before 5.
  vitest(words, { folder }) {
    const programs = path.join(folder, 'dist', 'chunks');
    const tells = name => fs.readFileSync(path.join(programs, name), 'utf8').includes('onTestRunStart');
    if (!fs.readdirSync(programs).filter(name => name.endsWith('.js')).some(tells)) return [];
    const asked = `import { parseCLI, resolveConfig } from '${pathToFileURL(path.join(folder, 'dist', 'node.js'))}';
      const config = await resolveConfig(parseCLI(['vitest', ...process.argv.slice(1)]).options);
      console.log(JSON.stringify({ reporters: (config.test || config.vitestConfig).reporters }, null, 1));
      process.exit();`;   // a plugin of the project can keep the process open
    return beside('--reporter', words,
      () => object(ask(['--input-type=module', '--eval', asked, '--', ...words])).reporters);
  },
  // jestjs.io/docs/cli, `--showConfig`
  jest: (words, { main }) => beside('--reporters', words,
    () => object(ask([main, '--showConfig', ...words])).globalConfig.reporters || [['default']]),
  // Its help names the option from 1.63.
  playwright: (words, { main }) => (words[0] === 'test' && ask([main, 'test', '--help']).includes('--add-reporter')
    ? [`--add-reporter=${__filename}`] : []),
  // The same process again (`process.execve`, from 22.15) with this file as one more reporter, which Node loads before the
  // first test. Where there is more than one each needs a destination, and the usual one is there only if it is named
  // («Multiple reporters»). There is no count where a configuration file can name another, where the files are no tests of
  // their own, and where Node refuses the command.
  'node:test'(words, { file }) {
    const { argv, argv0, env, execArgv, execPath } = process, all = [...env.NODE_OPTIONS.split(' '), ...execArgv];
    const given = option => all.filter(word => word === option || word.startsWith(`${option}=`)).length;
    const named = given('--test-reporter'), placed = given('--test-reporter-destination');
    if (execArgv.includes(FILES)) require('events').defaultMaxListeners += 5;   // or Node warns of a leak from three on
    else if (!/config-file|isolation[= ]none/.test(all.join(' ')) && (named === placed || (named === 1 && !placed))) {
      const usual = () => (isatty(1) || !ask(['--test', '/dev/null']).startsWith('TAP') ? 'spec' : 'tap');
      const out = '--test-reporter-destination=stdout';
      process.execve(execPath, [argv0, ...execArgv, ...(named ? [] : [`--test-reporter=${usual()}`]), ...(placed ? [] : [out]),
        FILES, out, '--', ...argv.slice(1)], { ...env, DAODAN_PROGRESS: file });
    }
    return [];
  },
};

// The tool of `ADDED` that a program is, by the command its package gives it, and the package's folder.
function program(main) {
  for (let folder = path.dirname(main); folder !== path.dirname(folder); folder = path.dirname(folder)) {
    const manifest = path.join(folder, 'package.json');
    const { name, bin } = fs.existsSync(manifest) ? JSON.parse(fs.readFileSync(manifest, 'utf8')) : {};
    const tool = typeof bin === 'string' ? name : Object.keys(bin || {}).find(command => ADDED[command]);
    if (name) return { main, folder, tool };
  }
  return {};
}

if (process.env.DAODAN_PROGRESS) quiet(() => {
  const own = process.execArgv.includes('--test'), words = process.argv.slice(2);
  const found = own ? { tool: 'node:test' } : program(fs.realpathSync(process.argv[1]));
  if (!ADDED[found.tool]) return;   // npm, or a program of the project's: the tool comes after
  const file = process.env.DAODAN_PROGRESS;
  delete process.env.DAODAN_PROGRESS;
  process.env.NODE_OPTIONS = process.env.NODE_OPTIONS.replace(`--require ${__filename}`, '').trim();
  const added = ADDED[found.tool](words, { ...found, file }), last = words.indexOf('--');
  global[KEPT] = { file, added };
  process.argv.splice(last < 0 ? process.argv.length : last + 2, 0, ...added);
});
