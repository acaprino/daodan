# Ora (`ora`)

Written by `python tests/references/case_pages.py` from the references in `examples/ora/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/sindresorhus/ora |
| commit | 413994cb92cc3e895203ac02dae7aa7b75c01e76 |
| licence | MIT |
| why | Ora is an ESM npm library that draws an animated terminal spinner with success, failure, warning and info results and a promise wrapper; the case proves a single-file library at the repository root with a hand-written index.d.ts, no lockfile (package-lock=false), eight runtime dependencies, a node:test suite behind xo in one npm script that sets NODE_ENV=test, three runnable root example scripts and a Node 26/22 CI matrix. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 18 |
| flows | 10 |
| flow steps | 43 |
| modules | 1 |
| entry points | 9 |
| routes joined to callers | 0 |
| external calls | 3 |
| stores | 0 |
| declared commands | 4 |
| proposed commands | 2 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | family | role | mode | evidence | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ora | altro |  |  |  | ESM npm library that draws an animated spinner in the terminal and ends it with a success, failure, warning or info line, with its node:test suite, three runnable example scripts and a GitHub Actions CI workflow. | . | `[{"at": "package.json:2", "has": "\"name\": \"ora\""}, {"at": "package.json:4", "has": "Elegant terminal spinner"}]` |  |  |  |  |  |
| Spinner library | altro |  | Ora |  | The published package (files: index.js and index.d.ts): the Ora spinner class, the ora() factory, oraPromise, the terminal layout helpers and the hand-written type declarations. | index.js, index.d.ts | `[{"at": "package.json:12", "has": "\"default\": \"./index.js\""}, {"at": "package.json:22", "has": "\"index.js\""}]` |  |  |  |  |  |
| Test suite | altro |  | Ora |  | node:test suite of 223 tests (210 top-level test() calls and 13 from parameterized loops) that drives spinners on PassThrough streams and replays their output on a fake terminal (TerminalState) to check what a terminal would show. | test.js | `[{"at": "test.js:9", "has": "import test from 'node:test';"}, {"at": "test.js:25", "has": "class TerminalState"}]` |  |  |  |  |  |
| Examples | altro |  | Ora |  | Three runnable terminal scripts at the repository root that show the spinner off: the options and spinners, text taller than the terminal, and console output while spinning. | example.js, example-overflow.js, example-console-integration.js | `[{"at": "example.js:76", "has": "$ node example.js nameOfSpinner"}, {"at": "example-console-integration.js:4", "has": "Unicorn Console Integration Demo"}]` |  |  |  |  |  |
| Package manifest | altro |  | Ora |  | npm manifest with the exports, the test script, the eight runtime dependencies and the devDependencies; .npmrc turns the lockfile off. | package.json, .npmrc | `[{"at": "package.json:19", "has": "\"test\": \"xo && NODE_ENV=test node --test test.js\""}, {"at": ".npmrc:1", "has": "package-lock=false"}]` |  |  |  |  |  |
| CI workflow | altro |  | Ora | Github Actions | GitHub Actions workflow that installs the dependencies and runs npm test on Node.js 26 and 22 for every push and pull request. | .github/workflows/main.yml | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}, {"at": ".github/workflows/main.yml:21", "has": "npm test"}]` |  |  |  |  |  |
| Spinner API | funzionalità |  | Spinner library |  | The ora() factory and the Ora class: options and setters, frame building, rendering with synchronized output, cursor hiding, stdin discarding, the stdout and stderr write hooks, stop and the succeed, fail, warn, info and stopAndPersist results. | index.js::Ora, index.js::ora, index.d.ts | `[{"at": "index.js:124", "has": "class Ora {"}, {"at": "index.js:819", "has": "export default function ora(options)"}, {"at": "index.d.ts:202", "has": "export interface Ora"}]` |  |  |  |  |  |
| Promise spinner | funzionalità |  | Spinner library |  | oraPromise: starts a spinner for a promise or a promise-returning function and ends it with the success or failure symbol and text. | index.js::oraPromise | `[{"at": "index.js:823", "has": "export async function oraPromise(action, options)"}, {"at": "index.d.ts:375", "has": "export function oraPromise<T>("}]` |  |  |  |  |  |
| Frame layout | funzionalità |  | Spinner library |  | Lays text out in terminal rows the way a terminal shows it (grapheme widths, tabs, carriage returns), to count the rows to erase and to truncate a frame taller than the screen. | index.js::layOut, index.js::rowCount | `[{"at": "index.js:40", "has": "const layOut = (text, columns) =>"}, {"at": "index.js:107", "has": "const rowCount = (text, columns)"}]` |  |  |  |  |  |
| Spinner showcase | applicazione |  | Examples | Terminal | Terminal script that runs two spinners over 14 seconds, changing color, indent, spinner, prefix and suffix text, then stops with a custom symbol; the spinner name comes from its first argument. | example.js | `[{"at": "example.js:9", "has": "spinner: process.argv[2]"}, {"at": "example.js:68", "has": "spinner.stopAndPersist({"}]` |  |  |  |  |  |
| Overflow demo | applicazione |  | Examples | Terminal | Terminal script that starts a spinner whose text is ten lines taller than the terminal, to show the truncation and clean erase of tall frames. | example-overflow.js | `[{"at": "example-overflow.js:6", "has": "Terminal Height Overflow Test"}, {"at": "example-overflow.js:23", "has": "const spinner = ora({"}]` |  |  |  |  |  |
| Console integration demo | applicazione |  | Examples | Terminal | Terminal script that runs three successive spinners while writing console.error and console.warn lines, to show external output kept above the spinner. | example-console-integration.js | `[{"at": "example-console-integration.js:9", "has": "const collectUnicorns = ora({"}, {"at": "example-console-integration.js:15", "has": "console.error(chalk.cyan("}]` |  |  |  |  |  |
| Calling program | applicazione | external |  |  | Any program that installs ora from npm, imports it, starts a spinner around its work and may write its own console output meanwhile. |  | `[{"at": "readme.md:22", "has": "import ora from 'ora';"}, {"at": "readme.md:24", "has": "const spinner = ora('Loading unicorns').start();"}]` | piattaforma di integrazione | Node.js command-line program that imports ora to show progress | in-process ESM import and calls of the ora API | readme.md:22, readme.md:24, package.json:10 |  |
| Terminal | dispositivo | external |  |  | The terminal emulator the spinner writes to (stderr by default); whether its stream is an interactive TTY, its Unicode support, columns and rows decide whether and how the spinner is drawn. |  | `[{"at": "index.js:150", "has": "stream: process.stderr"}, {"at": "index.js:164", "has": "isInteractive({stream: this.#stream})"}]` |  |  |  | index.js:164, index.js:338, index.js:662 |  |
| Developer | attore | external |  |  | The contributor or maintainer who runs the tests and the example scripts. |  | `[{"at": "package.json:19", "has": "\"test\":"}, {"at": "example.js:76", "has": "node example.js"}]` |  |  |  | package.json:19, example.js:76 |  |
| GitHub | servizio o API | external |  |  | Hosts sindresorhus/ora, whose pushes and pull requests start the CI workflow. |  | `[{"at": "package.json:6", "has": "\"repository\": \"sindresorhus/ora\""}, {"at": ".github/workflows/main.yml:16", "has": "actions/checkout@v7"}]` | provider | source repository, pull requests and sponsorship | Git hosting and repository events | package.json:6, package.json:7 | github |
| Github Actions | servizio o API | external |  |  | Runs the test job on ubuntu-latest for Node.js 26 and 22. |  | `[{"at": ".github/workflows/main.yml:8", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/main.yml:17", "has": "actions/setup-node@v7"}]` | provider | CI runner for the test matrix | workflow YAML run on push and pull_request events | .github/workflows/main.yml:2, .github/workflows/main.yml:8 | github.actions |
| npm | servizio o API | external |  |  | The npm registry from which CI installs the dependencies and from which callers install ora. |  | `[{"at": ".github/workflows/main.yml:20", "has": "npm install"}, {"at": "readme.md:14", "has": "npm install ora"}]` | provider | package registry of the dependencies and of the published package | npm install at build time; callers install the package from it | .github/workflows/main.yml:20, readme.md:14, package.json:41 | npm |

## 4. Flows

### Spinner animation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Spinner API, Frame layout, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | ora(text or options).start() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | the spinner frame, prefix, text and suffix redrawn at each interval of the spinner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Spinner API | text or options of the spinner, then start() | chiama | index.js:713 | start(text) { |
| 2 | Spinner API | Terminal | hide-cursor escape code | scrive | index.js:735 | cliCursor.hide(this.#stream); |
| 3 | Spinner API | Terminal | keyboard input discarded while spinning | usa | index.js:739 | stdinDiscarder.start(); |
| 4 | Spinner API | Frame layout | frame text and terminal width | chiama | index.js:656 | layOut(frameContent, columns) |
| 5 | Spinner API | Terminal | erase of the previous frame and the next frame inside synchronized output codes | scrive | index.js:689 | this.#stream.write(frameContent) |

### Spinner result line

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Spinner API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | spinner.succeed(), .fail(), .warn(), .info() or .stopAndPersist() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | the spinner replaced by a persistent result line, cursor shown again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Spinner API | succeed, fail, warn or info call with the final text | chiama | index.js:777 | succeed(text) { |
| 2 | Spinner API | Terminal | erase of the rows of the last frame | scrive | index.js:380 | this.#stream.clearLine(1); |
| 3 | Spinner API | Terminal | final line with the log symbol, text, prefix and suffix | scrive | index.js:813 | this.#stream.write(textToWrite) |

### Promise progress display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Promise spinner, Spinner API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | await oraPromise(action, options) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Promise spinner | the result of the action, or its error thrown again |
| state change | Terminal | a success or failure line in place of the spinner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Promise spinner | promise or promise-returning action with success and fail texts | chiama | index.js:823 | export async function oraPromise(action, options) |
| 2 | Promise spinner | Spinner API | options of the spinner to start | chiama | index.js:838 | ora(options).start() |
| 3 | Promise spinner | Spinner API | failure symbol and text resolved from the error | chiama | index.js:853 | spinner.stopAndPersist({symbol: failSymbol ?? logSymbols.error, text}); |
| 4 | Promise spinner | Spinner API | success symbol and text resolved from the result | chiama | index.js:871 | spinner.stopAndPersist({symbol: successSymbol ?? logSymbols.success, text}); |
| 5 | Spinner API | Terminal | final success or failure line | scrive | index.js:813 | this.#stream.write(textToWrite) |

### Console output while spinning

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Spinner API, Frame layout, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | console.log(...) or console.error(...) while a spinner runs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | the external line above the spinner; the spinner pauses until an unfinished line ends with a newline |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Spinner API | console.log, console.error or a direct write to stdout or stderr, caught by the hooked write | chiama | index.js:404 | stream.write = (chunk, encoding, callback) => |
| 2 | Spinner API | Frame layout | last rendered frame laid out again when the terminal width changed since it was drawn | chiama | index.js:357 | rowCount(this.#renderedFrame, columns) |
| 3 | Spinner API | Terminal | erase of the frame, then the external chunk as written | scrive | index.js:469 | originalWrite.call(stream, chunk, encoding, callback) |
| 4 | Spinner API | Terminal | frame redrawn below a completed line | scrive | index.js:472 | this.#tryRender(); |

### Terminal capability detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Calling program, Terminal, Spinner API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | ora(options) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Spinner API | animated or written as plain '- text' lines; dots or line spinner; width and height that bound the frame |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Spinner API | options without isEnabled or spinner | chiama | index.js:141 | constructor(options) { |
| 2 | Terminal | Spinner API | whether the output stream is an interactive TTY | legge | index.js:164 | isInteractive({stream: this.#stream}) |
| 3 | Terminal | Spinner API | whether the terminal supports Unicode | legge | index.js:512 | isUnicodeSupported() |
| 4 | Terminal | Spinner API | columns and rows of the stream | legge | index.js:338 | this.#stream.columns \|\| 80 |

### Spinner showcase

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Spinner showcase, Spinner API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | node example.js nameOfSpinner |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | 14 seconds of spinner variants ending in an info line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Spinner showcase | optional cli-spinners name as first argument | attiva | example.js:9 | spinner: process.argv[2] |
| 2 | Spinner showcase | Spinner API | start, color, indent, spinner, prefix and suffix changes | chiama | example.js:17 | spinnerDiscardingStdin.start(); |
| 3 | Spinner showcase | Spinner API | final info symbol and text | chiama | example.js:68 | spinner.stopAndPersist({ |
| 4 | Spinner API | Terminal | spinner frames and result lines | scrive | index.js:689 | this.#stream.write(frameContent) |

### Overflow demo

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Overflow demo, Spinner API, Frame layout, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script example-overflow.js is run with Node.js |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | a truncated frame updated three times, then a success line and no leftover frames |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Overflow demo | start of the script | attiva | example-overflow.js:1 | #!/usr/bin/env node |
| 2 | Overflow demo | Spinner API | spinner text ten lines taller than the terminal | chiama | example-overflow.js:23 | const spinner = ora({ |
| 3 | Spinner API | Frame layout | frame and truncation message measured against the row budget | chiama | index.js:666 | rowCount(message, columns) > maxRows |
| 4 | Spinner API | Terminal | frame cut to the screen height with the truncation message | scrive | index.js:685 | STYLE_RESET + message |

### Console integration demo

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Console integration demo, Spinner API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script example-console-integration.js is run with Node.js |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | three spinners ending in success lines, with the console lines kept above them, and a summary |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Console integration demo | start of the script | attiva | example-console-integration.js:4 | Unicorn Console Integration Demo |
| 2 | Console integration demo | Spinner API | start of a magenta spinner | chiama | example-console-integration.js:12 | }).start(); |
| 3 | Console integration demo | Spinner API | console.error and console.warn lines caught by the stderr hook | chiama | example-console-integration.js:15 | console.error(chalk.cyan( |
| 4 | Spinner API | Terminal | each external line above the redrawn spinner | scrive | index.js:469 | originalWrite.call(stream, chunk, encoding, callback) |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, CI workflow, npm, Package manifest, Test suite, Spinner API, Promise spinner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | CI workflow | status of the test job for Node.js 26 and 22 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push or pull request event | attiva | .github/workflows/main.yml:3 | - push |
| 2 | Github Actions | CI workflow | one test job per Node.js version of the matrix | attiva | .github/workflows/main.yml:12 | node-version: |
| 3 | npm | CI workflow | dependencies and devDependencies, without a lockfile | legge | .github/workflows/main.yml:20 | npm install |
| 4 | CI workflow | Package manifest | npm test | attiva | .github/workflows/main.yml:21 | npm test |
| 5 | Package manifest | Test suite | xo lint, then node --test test.js with NODE_ENV=test | attiva | package.json:19 | NODE_ENV=test node --test test.js |
| 6 | Test suite | Spinner API | spinners on PassThrough streams read back as terminal screens | chiama | test.js:449 | const spinner = ora({ |
| 7 | Test suite | Promise spinner | resolving and rejecting actions | chiama | test.js:932 | oraPromise(resolves, { |

### Local test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Package manifest, Test suite, Spinner API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | npm test |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Test suite | lint errors or the node:test report of the 223 tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Package manifest | npm test | attiva | package.json:19 | "test": |
| 2 | Package manifest | Test suite | xo lint, then node --test test.js with NODE_ENV=test | attiva | package.json:19 | NODE_ENV=test node --test test.js |
| 3 | Test suite | Spinner API | spinners on PassThrough streams read back as terminal screens | chiama | test.js:449 | const spinner = ora({ |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ora | . | npm | package.json |  | javascript, typescript, yaml | `[{"tool": "node", "version": ">=22", "declared_in": "package.json:16"}, {"tool": "node", "version": "26", "declared_in": ".github/workflows/main.yml:13"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/main.yml:14"}]` | node, esm, npm, typescript declarations, chalk, cli-cursor, cli-spinners, is-interactive, is-unicode-supported, log-symbols, stdin-discarder, string-width, node:test, xo, get-stream, @types/node, github-actions | `{"command": "xo && NODE_ENV=test node --test test.js", "declared_in": "package.json:19", "runner": "node:test", "source": "project"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/main.yml:1 | github.actions | .github/workflows/main.yml |
| GitHub | servizio o API | package.json:6, package.json:7 | github | .github/workflows/main.yml:16 |
| npm | servizio o API | package.json:41, .npmrc:1 | npm | .github/workflows/main.yml:20 |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| ora | Default export: returns a new Ora spinner from a text or an options object | index.js::ora | index.js:819 |
| ora | Starts a spinner for a promise or promise-returning action and ends it with succeed or fail | index.js::oraPromise | index.js:823 |
| ora | Re-export of the cli-spinners collection | index.js::spinners | index.js:879 |
| ora | Hand-written type declarations exposed through the types condition of exports | index.d.ts::Ora | index.d.ts:202 |

### main

| module | what | at |
| --- | --- | --- |
| ora | Spinner showcase example; the spinner name comes from process.argv[2] | example.js:17 |
| ora | Overflow demo: a spinner whose text is taller than the terminal | example-overflow.js:23 |
| ora | Console integration demo: console.error and console.warn while spinners run | example-console-integration.js:9 |

### test

| module | at | runner | tests |
| --- | --- | --- | --- |
| ora | test.js:468 | node:test | 223 |

### workflow

| module | what | at |
| --- | --- | --- |
| ora | GitHub Actions CI on push and pull_request: npm install and npm test on Node.js 26 and 22 | .github/workflows/main.yml:2 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | checks out the repository with actions/checkout@v7 | .github/workflows/main.yml:16 |
| github.actions | installs the Node.js version of the matrix with actions/setup-node@v7 | .github/workflows/main.yml:17 |
| npm | installs the dependencies and devDependencies from the npm registry, without a lockfile | .github/workflows/main.yml:20 |

## 12. Stores

None.

## 13. Configuration

| kind | declared_in | key | value | reads | note |
| --- | --- | --- | --- | --- | --- |
| environment variable | package.json:19 | NODE_ENV | test | index.js:186 | With NODE_ENV=test the Ora constructor defines the _stream, _isEnabled, _linesToClear, _frameIndex, _renderedFrame, _renderedColumns and _lineCount accessors the tests read. |
| package.json entry points | package.json:10 | exports | types ./index.d.ts, default ./index.js |  |  |
| package.json published files | package.json:21 | files | index.js, index.d.ts |  |  |
| npm setting | .npmrc:1 | package-lock | false |  |  |
| command-line argument of example.js | example.js:76 | process.argv[2] | name of a cli-spinners spinner | example.js:9, example.js:14 |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | shell | env | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | ora |  | . | npm, test | ci | dichiarato | .github/workflows/main.yml:21 | run: npm test | Runs the package's test script (xo, then the node:test suite with NODE_ENV=test) on Node.js 26 and 22 in CI. | node:test | unit | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:19"}]}` | The matrix is at .github/workflows/main.yml:12-14; the job is not fail-fast. | not measured |  |  |  |
| tests | ora |  | . | xo, &&, NODE_ENV=test, node, --test, test.js | project | dichiarato | package.json:19 | NODE_ENV=test node --test test.js | Lints with xo, then runs the 223 tests of test.js (210 top-level test() calls and 13 more from four parameterized loops) with node --test and NODE_ENV=test. | node:test | unit |  | `{"tools": [{"name": "node", "at": "package.json:16"}], "commands": [{"name": "npm install", "at": ".github/workflows/main.yml:20"}], "env": [{"name": "NODE_ENV", "at": "index.js:186"}]}` | NODE_ENV=test is written in front of node only, not of xo; it makes the Ora constructor expose the private-state accessors the tests read (index.js:186-231). The tests drive spinners on PassThrough streams and a fake terminal, so no real terminal is needed. | not measured | yes | `{"NODE_ENV": "test"}` |  |
| prepares | ora |  | . | npm, install | ci | dichiarato | .github/workflows/main.yml:20 | run: npm install | Installs the dependencies and devDependencies before the tests in CI. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:19"}], "files": [{"name": ".npmrc", "at": ".npmrc:1"}]}` | .npmrc turns the lockfile off, so versions resolve from the ranges of package.json at each install. | not measured |  |  |  |
| starts | ora | Spinner showcase | . | node, example.js, nameOfSpinner | project | dichiarato | example.js:76 | $ node example.js nameOfSpinner | Runs two spinners for 14 seconds through color, indent, spinner, prefix and suffix changes, then stops with an info line. |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": "package.json:16"}]}` | Only a comment of the script writes the command; nameOfSpinner is a placeholder for a cli-spinners name and may be left out (the default spinner is used); written literally it throws 'There is no built-in spinner named' (index.js:509-511), so a real name replaces it. readme.md:66 points to example.js for trying spinners. | not measured |  |  | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | ora | Overflow demo | . | node, example-overflow.js | proposal | proposto | Starts a spinner whose text is ten lines taller than the terminal, updates it three times and ends with a success line. | The script is an ESM module (type module) with a node shebang, imports the runtime dependency chalk and ./index.js, and nothing in the project names a command for it; its git mode is 100644, so it is run through node rather than directly. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": "package.json:16"}]}` | example-overflow.js:1, package.json:9, package.json:16, package.json:42 | not measured |
| starts | ora | Console integration demo | . | node, example-console-integration.js | proposal | proposto | Runs three successive spinners while writing console.error and console.warn lines, then prints a summary. | The script is an ESM module (type module) that imports the runtime dependency chalk and ./index.js, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": "package.json:16"}]}` | example-console-integration.js:1, package.json:9, package.json:16, package.json:42 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | Set to test by the npm test script, so the Ora constructor defines the private-state accessors that test.js reads; any other value leaves them out. | no | ora | tests | index.js:186 | yes |  | `[{"where": "script", "at": "package.json:19", "how": "literal"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Documentation, media and repository metadata (readme.md, license, .github/security.md, screenshot.svg, screenshot.json, screenshot-2.gif, screenshot-spinner.gif, .editorconfig, .gitattributes, .gitignore) | Documentation, images, an asciinema recording behind the readme screenshot and editor or Git settings rather than code; owned only by the root Ora node (.). |
| Release and publication of ora to npm | No workflow, script or release file in the repository publishes the package; the release happens outside the checkout, so no release flow is drawn. |
| Runtime dependencies (chalk, cli-cursor, cli-spinners, is-interactive, is-unicode-supported, log-symbols, stdin-discarder, string-width) | They are libraries, not nodes; their own reads of the environment (color, CI and terminal variables) live in node_modules, outside the checkout, so no arrow is drawn from them. |
| How example-overflow.js and example-console-integration.js are started | No script, documentation or configuration names a command for them; example-overflow.js has a node shebang but is checked in with mode 100644. Only example.js has a command, in its own comment (example.js:76). |

### Of the graph

| what | class |
| --- | --- |
| ora is an in-process library: no server, route, screen or worker; callers import index.js. The only runnable files are the three example scripts. | library_without_runtime_entry |
| .npmrc:1 sets package-lock=false and .gitignore drops yarn.lock: dependency versions are ranges resolved at install time. | no_lockfile |
| entry_points.test gives test.js once with its count of tests at run (223: 210 top-level test() calls and 13 from the four parameterized loops at test.js:634, 701, 2823 and 3127) rather than each test. | grouped_test_entries |
| is-interactive, is-unicode-supported and chalk read terminal, CI and color variables inside node_modules, outside the checkout; only NODE_ENV is read by the project's own code. | environment_read_by_dependencies |
| no workflow or script publishes ora to npm; the release is done outside the checkout. | release_outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ora | ora itself is a library: nothing starts it, and it has no build step | package.json exports index.js as it is (files: index.js, index.d.ts) and declares no start or build script; a caller imports it. Only the three example scripts, entered as starts of their interfaces, run on their own. | not_started |
| ora | no debug command declared for ora or its examples | No launch configuration or --inspect script exists; the module is a library, and the examples are short scripts with no documented way to attach. | no_debug |
| ora | Spinner showcase has no test | No test imports or runs example.js. | no_ui_tests |
| ora | Overflow demo has no test | No test imports or runs example-overflow.js. | no_ui_tests |
| ora | Console integration demo has no test | No test imports or runs example-console-integration.js. | no_ui_tests |
| ora | the system has no login | ora is an in-process terminal spinner library with no server, account or authentication. | no_login |
| ora | xo lint inside the test script (package.json:19) | Linting is none of the five kinds; it runs as the first part of npm test. | other_kind |
| ora | how ora is released and published to npm | No workflow, script or release file in the repository publishes the package. | not_established |
