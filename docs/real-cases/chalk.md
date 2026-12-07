# Chalk (`chalk`)

Written by `python tests/references/case_pages.py` from the references in `examples/chalk/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/chalk/chalk |
| commit | 72110019e147683f60e13fa0ff5c14a0c27cd9fe |
| licence | MIT |
| why | Chalk is a zero-dependency ESM npm library for styling terminal strings with ANSI escape codes; the case proves a library with vendored copies of ansi-styles and supports-color reached through package.json subpath imports (one with a node/browser condition), hand-written type declarations, no lockfile (package-lock=false), node:test tests behind an xo/c8/tsc npm script, a Node 26/22 CI matrix, two runnable terminal examples and a node:bench benchmark. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 23 |
| flows | 7 |
| flow steps | 34 |
| modules | 1 |
| entry points | 17 |
| routes joined to callers | 0 |
| external calls | 3 |
| stores | 0 |
| declared commands | 3 |
| proposed commands | 2 |
| environment variables | 18 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | family | role | mode | evidence | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chalk | altro |  |  |  | Zero-dependency ESM npm library that styles terminal strings with ANSI escape codes, with its node:test suite, two terminal examples, a benchmark and a GitHub Actions CI workflow. | . | `[{"at": "package.json:2", "has": "\"name\": \"chalk\""}, {"at": "package.json:4", "has": "Terminal string styling done right"}]` |  |  |  |  |  |
| Styling library | altro |  | Chalk |  | The published package (files: source): the chainable chalk API, its hand-written type declarations, the escape code helpers and the vendored ansi-styles and supports-color copies. | source | `[{"at": "package.json:11", "has": "\"default\": \"./source/index.js\""}, {"at": "package.json:29", "has": "\"source\""}]` |  |  |  |  |  |
| Test suite | altro |  | Chalk |  | node:test suite run under c8 coverage, with two child-process fixtures that let color detection run in a clean environment. | test | `[{"at": "package.json:25", "has": "c8 node --test 'test/[!_]*.js'"}, {"at": "test/chalk.js:2", "has": "import {test} from 'node:test';"}]` |  |  |  |  |  |
| Examples | altro |  | Chalk |  | Two runnable terminal scripts that show chalk off: an animated rainbow and the list of styles used for the readme screenshot. | examples | `[{"at": "examples/rainbow.js:37", "has": "await animateString('We hope you enjoy Chalk! <3');"}, {"at": "examples/screenshot.js:5", "has": "// Generates screenshot"}]` |  |  |  |  |  |
| Benchmark | altro |  | Chalk |  | node:bench suite that times one to three chained styles, cached builders, line breaks, nesting and template literals at level 3. | benchmark.js | `[{"at": "benchmark.js:1", "has": "import {suite, bench} from 'node:bench';"}, {"at": "benchmark.js:26", "has": "suite('chalk'"}]` |  |  |  |  |  |
| Package manifest | altro |  | Chalk |  | npm manifest with the exports and subpath imports, the test and bench scripts, the xo and c8 settings and the devDependencies; .npmrc turns the lockfile off. | package.json, .npmrc | `[{"at": "package.json:13", "has": "\"imports\": {"}, {"at": ".npmrc:1", "has": "package-lock=false"}]` |  |  |  |  |  |
| CI workflow | altro |  | Chalk | Github Actions | GitHub Actions workflow that installs the devDependencies and runs npm test on Node.js 26 and 22 for every push and pull request. | .github/workflows/main.yml | `[{"at": ".github/workflows/main.yml:1", "has": "name: CI"}, {"at": ".github/workflows/main.yml:21", "has": "npm test"}]` |  |  |  |  |  |
| Chalk API | funzionalità |  | Styling library |  | The default chalk instance, chalkStderr and the Chalk class: chainable style getters, rgb/hex/ansi256 color functions, the level accessor and the builder that wraps text in escape codes. | source/index.js, source/index.d.ts | `[{"at": "source/index.js:45", "has": "export class Chalk"}, {"at": "source/index.js:238", "has": "export const chalkStderr"}, {"at": "source/index.d.ts:36", "has": "export interface ChalkInstance"}]` |  |  |  |  |  |
| Escape code utilities | funzionalità |  | Styling library |  | String helpers that re-open a style after a nested close code and close and re-open styles around LF and CRLF line breaks. | source/utilities.js | `[{"at": "source/utilities.js:2", "has": "export function stringReplaceAll"}, {"at": "source/utilities.js:21", "has": "export function stringEncaseCRLFWithFirstIndex"}]` |  |  |  |  |  |
| ANSI style codes | funzionalità |  | Styling library |  | Vendored copy of ansi-styles: open and close codes of every modifier, foreground, background and underline color, and the RGB, hex and ANSI 256 conversions. | source/vendor/ansi-styles | `[{"at": "source/vendor/ansi-styles/index.js:259", "has": "const ansiStyles = assembleStyles();"}, {"at": "source/vendor/ansi-styles/index.js:149", "has": "rgbToAnsi256: {"}]` |  |  |  |  |  |
| Color support detection | funzionalità |  | Styling library |  | Vendored copy of supports-color: in Node.js it derives a level 0-3 for stdout and stderr from flags, FORCE_COLOR, CI and terminal variables and the TTY; in a browser from the user agent. | source/vendor/supports-color | `[{"at": "source/vendor/supports-color/index.js:192", "has": "export function createSupportsColor"}, {"at": "source/vendor/supports-color/browser.js:13", "has": "globalThis.navigator.userAgent"}]` |  |  |  |  |  |
| Style and instance tests | funzionalità |  | Test suite |  | Tests of styling, nesting, line breaks, color downsampling, underline styles, levels, isolated instances and the visible modifier. | test/chalk.js, test/instance.js, test/visible.js, test/no-color-support.js, test/level.js | `[{"at": "test/chalk.js:18", "has": "don\\'t add any styling when called as the base function"}, {"at": "test/instance.js:7", "has": "create an isolated context where colors can be disabled"}]` |  |  |  |  |  |
| Color detection tests | funzionalità |  | Test suite |  | Tests of FORCE_COLOR values, --color flags and CI detection, each run in a child process with a clean environment. | test/force-color.js | `[{"at": "test/force-color.js:14", "has": "is an exact level, not a minimum"}, {"at": "test/force-color.js:10", "has": "extendEnv: false"}]` |  |  |  |  |  |
| Child-process fixtures | funzionalità |  | Test suite |  | Scripts the tests spawn with execa: one prints styled stdout and stderr text, the other prints the detected color level. | test/_fixture.js, test/_force-color-fixture.js | `[{"at": "test/_fixture.js:3", "has": "chalkStderr.hex('#ff6159')('testerr')"}, {"at": "test/_force-color-fixture.js:4", "has": "supportsColor.level"}]` |  |  |  |  |  |
| Rainbow animation | applicazione |  | Examples | Terminal | Terminal script that animates a sentence through the hue circle, one hex color per character, redrawn with log-update. | examples/rainbow.js | `[{"at": "examples/rainbow.js:21", "has": "chalk.hex(convertColor.hsl.hex(hue, 100, 50))"}, {"at": "examples/rainbow.js:31", "has": "updateLog(rainbow(string, index));"}]` |  |  |  |  |  |
| Style screenshot | applicazione |  | Examples | Terminal | Terminal script that prints every ansi-styles style name in its own style, the source of the readme screenshot. | examples/screenshot.js | `[{"at": "examples/screenshot.js:6", "has": "for (const key of Object.keys(styles))"}, {"at": "examples/screenshot.js:26", "has": "process.stdout.write(chalk[key](returnValue)"}]` |  |  |  |  |  |
| Calling program | applicazione | external |  |  | Any program that installs chalk from npm, imports it and prints the styled strings it returns. |  | `[{"at": "readme.md:47", "has": "import chalk from 'chalk';"}, {"at": "readme.md:49", "has": "console.log(chalk.blue('Hello world!'));"}]` | piattaforma di integrazione | Node.js or browser program that imports chalk to style its output | in-process ESM import and calls of the chalk API | readme.md:47, readme.md:49, package.json:9 |  |
| Terminal | dispositivo | external |  |  | The terminal emulator the calling program and the examples write to; its TTY status and TERM, COLORTERM and TERM_PROGRAM variables decide the color level. |  | `[{"at": "source/vendor/supports-color/index.js:202", "has": "tty.isatty(1)"}, {"at": "source/vendor/supports-color/index.js:146", "has": "env.COLORTERM === 'truecolor'"}]` |  |  |  | source/vendor/supports-color/index.js:202, source/vendor/supports-color/index.js:112 |  |
| Browser | dispositivo | external |  |  | A browser in which the default condition of #supports-color selects browser.js, which reads the navigator user agent for console color support. |  | `[{"at": "package.json:17", "has": "./source/vendor/supports-color/browser.js"}, {"at": "source/vendor/supports-color/browser.js:2", "has": "'navigator' in globalThis"}]` |  |  |  | package.json:17, source/vendor/supports-color/browser.js:2 |  |
| Developer | attore | external |  |  | The contributor or maintainer who runs the tests, the benchmark and the examples. |  | `[{"at": "package.json:25", "has": "\"test\":"}, {"at": "package.json:26", "has": "\"bench\":"}]` |  |  |  | package.json:25, package.json:26, contributing.md:1 |  |
| GitHub | servizio o API | external |  |  | Hosts chalk/chalk, whose pushes and pull requests start the CI workflow. |  | `[{"at": "package.json:6", "has": "\"repository\": \"chalk/chalk\""}, {"at": ".github/workflows/main.yml:16", "has": "actions/checkout@v7"}]` | provider | source repository, pull requests and sponsorship | Git hosting and repository events | package.json:6, package.json:7, .github/funding.yml:1 | github |
| Github Actions | servizio o API | external |  |  | Runs the test job on ubuntu-latest for Node.js 26 and 22. |  | `[{"at": ".github/workflows/main.yml:8", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/main.yml:17", "has": "actions/setup-node@v7"}]` | provider | CI runner for the test matrix | workflow YAML run on push and pull_request events | .github/workflows/main.yml:2, .github/workflows/main.yml:8 | github.actions |
| npm | servizio o API | external |  |  | The npm registry from which CI installs the devDependencies and from which callers install chalk. |  | `[{"at": ".github/workflows/main.yml:20", "has": "npm install"}, {"at": "readme.md:39", "has": "npm install chalk"}]` | provider | package registry of the devDependencies and of the published package | npm install at build time; the package is installed from it by callers | .github/workflows/main.yml:20, readme.md:39, package.json:53 | npm |

## 4. Flows

### Terminal string styling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Chalk API, ANSI style codes, Escape code utilities, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | chalk.<style>...(text), e.g. chalk.blue.bgRed.bold('Hello') |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Chalk API | the text wrapped in the open and close codes of the chain, or unchanged at level 0 |
| state change | Terminal | text shown in the requested colors and modifiers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Chalk API | chain of style names and the text to style | chiama | source/index.js:174 | const builder = (...arguments_) => |
| 2 | ANSI style codes | Chalk API | open and close escape codes of every style | legge | source/index.js:68 | Object.entries(ansiStyles) |
| 3 | Chalk API | Escape code utilities | text whose nested close codes must re-open the outer style | chiama | source/index.js:216 | stringReplaceAll(string, styler.close, styler.open) |
| 4 | Chalk API | Escape code utilities | text whose line breaks must close and re-open the styles | chiama | source/index.js:227 | stringEncaseCRLFWithFirstIndex(string, closeAll, openAll, lfIndex) |
| 5 | Calling program | Terminal | styled string | scrive | readme.md:49 | console.log(chalk.blue('Hello world!')); |

### Color level detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Calling program, Terminal, Browser, Color support detection, Chalk API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Calling program | the program imports chalk when it starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Chalk API | level 0-3 of the default chalk instance and of chalkStderr |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Color support detection | --color and --no-color command-line flags | legge | source/vendor/supports-color/index.js:7 | process.argv |
| 2 | Calling program | Color support detection | FORCE_COLOR, CI, TERM, COLORTERM and TERM_PROGRAM variables | legge | source/vendor/supports-color/index.js:14 | const {env} = process; |
| 3 | Terminal | Color support detection | whether stdout and stderr are TTYs | legge | source/vendor/supports-color/index.js:202 | tty.isatty(1) |
| 4 | Browser | Color support detection | Chromium brand version and user agent | legge | source/vendor/supports-color/browser.js:7 | userAgentData.brands.find |
| 5 | Color support detection | Chalk API | color level of stdout and of stderr | legge | source/index.js:8 | const {stdout: stdoutColor, stderr: stderrColor} = supportsColor; |

### RGB, hex and ANSI 256 color downsampling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling program, Chalk API, ANSI style codes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling program | chalk.rgb(r, g, b), chalk.hex('#...'), chalk.ansi256(n) and their bg and underline forms |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Chalk API | a builder whose open code is the closest color the level supports (16, 256 or truecolor) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling program | Chalk API | RGB triple, hex string or ANSI 256 code | chiama | source/index.js:124 | const styleFunction = function (first, second, third) |
| 2 | Chalk API | ANSI style codes | color to convert to the model of the current level | chiama | source/index.js:92 | ansiStyles.rgbToAnsi256(red, green, blue) |
| 3 | Chalk API | ANSI style codes | hex color to convert | chiama | source/index.js:97 | ansiStyles.hexToAnsi(hex) |

### Rainbow animation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Rainbow animation, Chalk API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script examples/rainbow.js is run with Node.js |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | the sentence cycles through the hue circle 1,800 times |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Rainbow animation | start of the example script | attiva | examples/rainbow.js:37 | await animateString( |
| 2 | Rainbow animation | Chalk API | one hex color per character | chiama | examples/rainbow.js:21 | chalk.hex(convertColor.hsl.hex(hue, 100, 50)) |
| 3 | Rainbow animation | Terminal | redrawn rainbow line | scrive | examples/rainbow.js:31 | updateLog(rainbow(string, index)); |

### Style screenshot

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Style screenshot, Chalk API, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | the script examples/screenshot.js is run with Node.js |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | every shown style printed once, as in media/screenshot.png |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Style screenshot | start of the example script | attiva | examples/screenshot.js:6 | for (const key of Object.keys(styles)) |
| 2 | Style screenshot | Chalk API | each style name with its own name as text | chiama | examples/screenshot.js:26 | chalk[key](returnValue) |
| 3 | Style screenshot | Terminal | row of style names in their own style | scrive | examples/screenshot.js:26 | process.stdout.write( |

### Test run in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, CI workflow, npm, Package manifest, Style and instance tests, Color detection tests, Child-process fixtures, Chalk API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull_request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Github Actions | pass or fail of xo, the coverage-measured tests and the tsc check on each Node.js version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push or pull request event | attiva | .github/workflows/main.yml:4 | pull_request |
| 2 | Github Actions | CI workflow | one test job per Node.js version (26, 22) | attiva | .github/workflows/main.yml:7 | matrix.node-version |
| 3 | GitHub | CI workflow | repository checkout | legge | .github/workflows/main.yml:16 | actions/checkout@v7 |
| 4 | npm | CI workflow | devDependencies | legge | .github/workflows/main.yml:20 | npm install |
| 5 | CI workflow | Package manifest | npm test | chiama | .github/workflows/main.yml:21 | npm test |
| 6 | Package manifest | Style and instance tests | test files not starting with _, run by node --test under c8 | attiva | package.json:25 | c8 node --test 'test/[!_]*.js' |
| 7 | Package manifest | Color detection tests | test files not starting with _, run by node --test under c8 | attiva | package.json:25 | c8 node --test 'test/[!_]*.js' |
| 8 | Chalk API | Package manifest | type declarations checked by tsc | legge | package.json:25 | tsc --noEmit --types node source/index.d.ts |
| 9 | Style and instance tests | Chalk API | styles, levels and instances under test | chiama | test/chalk.js:4 | import chalk, { |
| 10 | Style and instance tests | Child-process fixtures | empty environment, to check colors are off | chiama | test/level.js:43 | execaNode(fileURLToPath(new URL('_fixture.js', import.meta.url)) |
| 11 | Color detection tests | Child-process fixtures | FORCE_COLOR values and --color flags in a clean environment | chiama | test/force-color.js:10 | execaNode(fixture, flags |
| 12 | Chalk API | Child-process fixtures | detected color level, re-exported as supportsColor | legge | test/_force-color-fixture.js:1 | import {supportsColor} from '../source/index.js'; |

### Benchmark run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Package manifest, Benchmark, Chalk API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | npm run bench |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Benchmark | timings of each styling case reported by node:bench |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Package manifest | npm run bench | attiva | package.json:26 | "bench": |
| 2 | Package manifest | Benchmark | node --experimental-bench run of benchmark.js | attiva | package.json:26 | node --experimental-bench --bench benchmark.js |
| 3 | Benchmark | Chalk API | 10,000 styled strings per case at level 3 | chiama | benchmark.js:34 | chalk.red('the fox jumps over the lazy dog') |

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

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chalk | library | . | npm | package.json |  | javascript, typescript, yaml | `[{"tool": "node", "version": ">=22", "declared_in": "package.json:22"}, {"tool": "node", "version": "26", "declared_in": ".github/workflows/main.yml:13"}, {"tool": "node", "version": "22", "declared_in": ".github/workflows/main.yml:14"}]` | node, esm, npm, package.json subpath imports, typescript declarations, ansi-styles (vendored), supports-color (vendored), node:test, node:bench, c8, xo, typescript, execa, color-convert, log-update, github-actions | `{"command": "xo && c8 node --test 'test/[!_]*.js' && tsc --noEmit --types node source/index.d.ts", "declared_in": "package.json:25", "runner": "node:test", "source": "project"}` | no | Chalk: an ESM npm library for terminal string styling with ANSI escape codes, with vendored ansi-styles and supports-color. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/main.yml:1 | github.actions | .github/workflows/main.yml |
| GitHub | servizio o API | package.json:6, package.json:7 | github | .github/workflows/main.yml:16 |
| npm | servizio o API | package.json:53, .npmrc:1 | npm | .github/workflows/main.yml:20 |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| chalk | Default export: the chalk instance whose level is detected for stdout | source/index.js::chalk | source/index.js:259 |
| chalk | Class that returns an isolated chalk instance with its own level option | source/index.js::Chalk | source/index.js:45 |
| chalk | Instance whose level is detected for stderr | source/index.js::chalkStderr | source/index.js:238 |
| chalk | Color support detected for stdout (level, hasBasic, has256, has16m) or false | source/index.js::supportsColor | source/index.js:255 |
| chalk | Color support detected for stderr | source/index.js::supportsColorStderr | source/index.js:256 |
| chalk | Re-exported style name lists (modifierNames, foregroundColorNames, backgroundColorNames, underlineColorNames, colorNames) and their deprecated aliases | source/index.js::modifierNames | source/index.js:241 |
| chalk | Hand-written type declarations exposed through the types condition of exports | source/index.d.ts::ChalkInstance | source/index.d.ts:36 |

### main

| module | what | at | symbol |
| --- | --- | --- | --- |
| chalk | Rainbow animation example, top-level await | examples/rainbow.js:37 | examples/rainbow.js::animateString |
| chalk | Style screenshot example, top-level loop over ansi-styles names | examples/screenshot.js:6 |  |
| chalk | node:bench suite started by npm run bench | benchmark.js:26 |  |

### test

| module | at | runner | tests |
| --- | --- | --- | --- |
| chalk | test/chalk.js:18 | node:test | 31 |
| chalk | test/force-color.js:14 | node:test | 13 |
| chalk | test/instance.js:7 | node:test | 7 |
| chalk | test/level.js:9 | node:test | 4 |
| chalk | test/visible.js:7 | node:test | 3 |
| chalk | test/no-color-support.js:22 | node:test | 1 |

### workflow

| module | what | at |
| --- | --- | --- |
| chalk | GitHub Actions CI on push and pull_request: npm install and npm test on Node.js 26 and 22 | .github/workflows/main.yml:2 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| github | checks out the repository with actions/checkout@v7 | .github/workflows/main.yml:16 |
| github.actions | installs the Node.js version of the matrix with actions/setup-node@v7 | .github/workflows/main.yml:17 |
| npm | installs the devDependencies from the npm registry, without a lockfile | .github/workflows/main.yml:20 |

## 12. Stores

None.

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
| environment variable | source/vendor/supports-color/index.js:39 | FORCE_COLOR | source/vendor/supports-color/index.js:39, source/vendor/supports-color/index.js:35, source/vendor/supports-color/index.js:55 | 0 or false disables color, true or empty enables it and lets the level be detected, a number sets the level exactly (clamped to 3). |  |
| environment variable | source/vendor/supports-color/index.js:112 | TERM | source/vendor/supports-color/index.js:112, source/vendor/supports-color/index.js:150, source/vendor/supports-color/index.js:177, source/vendor/supports-color/index.js:181 |  |  |
| environment variable | source/vendor/supports-color/index.js:146 | COLORTERM | source/vendor/supports-color/index.js:146, source/vendor/supports-color/index.js:185 |  |  |
| environment variable | source/vendor/supports-color/index.js:162 | TERM_PROGRAM | source/vendor/supports-color/index.js:165 |  |  |
| environment variable | source/vendor/supports-color/index.js:163 | TERM_PROGRAM_VERSION | source/vendor/supports-color/index.js:163 |  |  |
| environment variable | source/vendor/supports-color/index.js:130 | CI | source/vendor/supports-color/index.js:130 | With CI set, GITHUB_ACTIONS, GITEA_ACTIONS or CIRCLECI give level 3; TRAVIS, APPVEYOR, GITLAB_CI, BUILDKITE, DRONE or CI_NAME=codeship give level 1 (lines 131 and 135). |  |
| environment variable | source/vendor/supports-color/index.js:102 | TF_BUILD | source/vendor/supports-color/index.js:102 | Azure DevOps: TF_BUILD with AGENT_NAME gives level 1 even without a TTY. |  |
| environment variable | source/vendor/supports-color/index.js:142 | TEAMCITY_VERSION | source/vendor/supports-color/index.js:143 |  |  |
| command-line flags of the calling process | source/vendor/supports-color/index.js:18, source/vendor/supports-color/index.js:25, source/vendor/supports-color/index.js:84, source/vendor/supports-color/index.js:90 | --color, --no-color, --color=256, --color=16m | source/vendor/supports-color/index.js:7 |  |  |
| package.json entry points | package.json:9 | exports |  |  | types ./source/index.d.ts, default ./source/index.js |
| package.json subpath imports | package.json:13 | imports | source/index.js:5, source/index.js:6 |  | #ansi-styles -> source/vendor/ansi-styles/index.js; #supports-color -> node: source/vendor/supports-color/index.js, default: source/vendor/supports-color/browser.js |
| npm setting | .npmrc:1 | package-lock |  |  | false |
| linter settings | package.json:64 | xo | package.json:25 |  | ignores source/vendor; six rules off |
| coverage settings | package.json:81 | c8 | package.json:25 |  | reporters text and lcov; excludes source/vendor |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | chalk | . | npm, test | ci | dichiarato | .github/workflows/main.yml:21 | run: npm test | Runs the package's test script (xo, the node:test suite under c8, tsc on the declarations) on Node.js 26 and 22 in CI. | node:test | unit | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:19"}]}` | The matrix is at .github/workflows/main.yml:12-14; the job is not fail-fast. | not measured |  |
| tests | chalk | . | xo, &&, c8, node, --test, 'test/[!_]*.js', &&, tsc, --noEmit, --types, node, source/index.d.ts | project | dichiarato | package.json:25 | c8 node --test 'test/[!_]*.js' | Lints with xo, runs every test file not starting with _ with node --test under c8 coverage, then type-checks source/index.d.ts with tsc. | node:test | unit |  | `{"tools": [{"name": "node", "at": "package.json:22"}], "commands": [{"name": "npm install", "at": ".github/workflows/main.yml:20"}]}` | The glob skips test/_fixture.js and test/_force-color-fixture.js, which the tests spawn with execa; c8 writes text and lcov reports and excludes source/vendor (package.json:81-89). | not measured | yes |
| prepares | chalk | . | npm, install | ci | dichiarato | .github/workflows/main.yml:20 | run: npm install | Installs the devDependencies before the tests in CI. |  |  |  | `{"tools": [{"name": "node", "at": ".github/workflows/main.yml:19"}], "files": [{"name": ".npmrc", "at": ".npmrc:1"}]}` | .npmrc turns the lockfile off, so versions resolve from the ranges of package.json at each install. | not measured |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | before | needs | rests_on | in_daodan | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | chalk | Rainbow animation | . | node, examples/rainbow.js | proposal | proposto | Animates the sentence 'We hope you enjoy Chalk! <3' through the hue circle in the terminal. | The example is an ESM script with top-level await (type module) that imports the devDependencies color-convert and log-update, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": "package.json:22"}]}` | examples/rainbow.js:37, package.json:8, package.json:22, package.json:57, package.json:59 | not measured |  |
| starts | chalk | Style screenshot | . | node, examples/screenshot.js | proposal | proposto | Prints every shown style name in its own style, as in the readme screenshot. | The example is an ESM script with top-level code that imports the devDependency ansi-styles, and nothing in the project names a command for it. | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/main.yml:20"}]` | `{"tools": [{"name": "node", "at": "package.json:22"}]}` | examples/screenshot.js:6, package.json:8, package.json:22, package.json:55 | not measured | Colors appear only when stdout is a color terminal, or with FORCE_COLOR set. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FORCE_COLOR | Forces color off (0, false), on with detection (true, empty) or to an exact level (1-3). | no | chalk | tests, starts | source/vendor/supports-color/index.js:39, source/vendor/supports-color/index.js:55 | no |  | `[{"where": "script", "at": "test/force-color.js:15", "how": "literal"}, {"where": "docs", "at": "readme.md:149", "how": "literal"}]` |
| TERM | Terminal type: dumb keeps the minimum level, -256color gives level 2, kitty, ghostty and wezterm level 3. | no | chalk | tests, starts | source/vendor/supports-color/index.js:112, source/vendor/supports-color/index.js:177 | no |  | `[{"where": "script", "at": "test/force-color.js:31", "how": "literal"}]` |
| COLORTERM | truecolor gives level 3; any other value gives level 1. | no | chalk | tests, starts | source/vendor/supports-color/index.js:146, source/vendor/supports-color/index.js:185 | no |  | `[{"where": "script", "at": "test/force-color.js:15", "how": "literal"}]` |
| TERM_PROGRAM | iTerm.app and Apple_Terminal select level 3 or 2. | no | chalk | starts | source/vendor/supports-color/index.js:165 | no |  |  |
| TERM_PROGRAM_VERSION | iTerm version: 3 or later gives level 3. | no | chalk | starts | source/vendor/supports-color/index.js:163 | no |  |  |
| CI | Marks a CI run; the CI vendor variables then decide the level. | no | chalk | tests, starts | source/vendor/supports-color/index.js:130 | no |  | `[{"where": "script", "at": "test/force-color.js:27", "how": "literal"}]` |
| GITHUB_ACTIONS | With CI, gives level 3 (as do GITEA_ACTIONS and CIRCLECI). | no | chalk | tests, starts | source/vendor/supports-color/index.js:131 | no |  | `[{"where": "script", "at": "test/force-color.js:27", "how": "literal"}]` |
| GITEA_ACTIONS | With CI, gives level 3. | no | chalk | starts | source/vendor/supports-color/index.js:131 | no |  |  |
| CIRCLECI | With CI, gives level 3. | no | chalk | starts | source/vendor/supports-color/index.js:131 | no |  |  |
| TRAVIS | With CI, gives level 1 (as do APPVEYOR, GITLAB_CI, BUILDKITE and DRONE). | no | chalk | starts | source/vendor/supports-color/index.js:135 | no |  |  |
| APPVEYOR | With CI, gives level 1. | no | chalk | starts | source/vendor/supports-color/index.js:135 | no |  |  |
| GITLAB_CI | With CI, gives level 1. | no | chalk | starts | source/vendor/supports-color/index.js:135 | no |  |  |
| BUILDKITE | With CI, gives level 1. | no | chalk | starts | source/vendor/supports-color/index.js:135 | no |  |  |
| DRONE | With CI, gives level 1. | no | chalk | starts | source/vendor/supports-color/index.js:135 | no |  |  |
| CI_NAME | With CI, codeship gives level 1. | no | chalk | starts | source/vendor/supports-color/index.js:135 | no |  |  |
| TF_BUILD | Azure DevOps: with AGENT_NAME, gives level 1 even without a TTY. | no | chalk | tests, starts | source/vendor/supports-color/index.js:102 | no |  | `[{"where": "script", "at": "test/force-color.js:65", "how": "literal"}]` |
| AGENT_NAME | Azure DevOps agent name, read with TF_BUILD. | no | chalk | tests, starts | source/vendor/supports-color/index.js:102 | no |  | `[{"where": "script", "at": "test/force-color.js:65", "how": "literal"}]` |
| TEAMCITY_VERSION | TeamCity 9.1 or later gives level 1, earlier versions 0. | no | chalk | starts | source/vendor/supports-color/index.js:143 | no |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Documentation, media and repository metadata (readme.md, contributing.md, code-of-conduct.md, license, .github/security.md, .github/funding.yml, media/, .editorconfig, .gitattributes, .gitignore) | Documentation, images and editor or Git settings rather than code; owned only by the root Chalk node (.). |
| Release and publication of chalk to npm | No workflow, script or release file in the repository publishes the package; the release happens outside the checkout, so no release flow is drawn. |
| Upstream origin and version of the vendored ansi-styles and supports-color copies | source/vendor/ carries no version, licence header or sync script; ansi-styles ^7.0.0 is a devDependency used only by examples/screenshot.js, and supports-color is declared nowhere. |
| How the examples are started | No script, documentation or configuration names a command for examples/rainbow.js or examples/screenshot.js; they are plain ESM scripts with top-level code. |
| Funding platforms named in .github/funding.yml (GitHub Sponsors, Open Collective, Tidelift) | They only drive the sponsor button of the repository page; no code or flow of the project uses them, so they are not nodes. |

### Of the graph

| what | class |
| --- | --- |
| chalk is an in-process library: no server, route, screen or worker; callers import source/index.js. The only runnable files are the two examples and the benchmark. | library_without_runtime_entry |
| .npmrc:1 sets package-lock=false and .gitignore drops yarn.lock: devDependency versions are ranges resolved at install time. | no_lockfile |
| source/vendor/ansi-styles and source/vendor/supports-color are copies of third-party packages with no recorded version; the public API is built on them. | vendored_code |
| entry_points.test lists the six test files with their counts of test() calls (59 in all) rather than each test. | grouped_test_entries |
| no workflow or script publishes chalk to npm; the release is done outside the checkout. | release_outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| chalk | chalk itself is a library: nothing starts it, and it has no build step | package.json exports source/index.js as it is (files: source) and declares no start or build script; a caller imports it. Only the two examples, proposed as starts of their interfaces, and the benchmark run. | not_started |
| chalk | no debug command declared for chalk or its examples | No launch configuration or --inspect script exists; the module is a library, and the examples are short scripts with no documented way to attach. | no_debug |
| chalk | Rainbow animation has no test | No test imports or runs examples/rainbow.js. | no_ui_tests |
| chalk | Style screenshot has no test | No test imports or runs examples/screenshot.js. | no_ui_tests |
| chalk | the system has no login | chalk is an in-process styling library with no server, account or authentication. | no_login |
| chalk | xo lint and tsc type-check inside the test script (package.json:25), and the benchmark npm run bench = node --experimental-bench --bench benchmark.js (package.json:26) | Linting, type-checking and benchmarking are none of the five kinds; the first two run as part of npm test. | other_kind |
| chalk | how chalk is released and published to npm | No workflow, script or release file in the repository publishes the package. | not_established |
