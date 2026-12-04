# clsx (`clsx`)

Written by `python tests/references/case_pages.py` from the references in `examples/clsx/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/lukeed/clsx |
| commit | 925494cf31bcd97d3337aacd34e659e80cae7fe2 |
| licence | MIT |
| why | Minimal zero-runtime-dependency JavaScript/TypeScript utility library (clsx and clsx/lite) with a custom Node.js + Terser build script (bin/index.js) emitting ESM/CJS/UMD bundles into gitignored dist/, dual .d.ts/.d.mts type declarations, uvu + esm test suite, an unnamed nested private bench/package.json benchmarking local ../dist/* against published clsx@1.1.0, gitignored lockfiles, and a GitHub Actions Node 8-18 matrix with c8 coverage upload to Codecov. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 13 |
| flows | 6 |
| flow steps | 15 |
| modules | 2 |
| entry points | 7 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 2 |
| declared commands | 6 |
| proposed commands | 0 |
| environment variables | 1 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clsx | altro |  |  | Tiny zero-dependency JavaScript and TypeScript utility library for conditionally joining className strings, shipped in full (clsx) and string-only (clsx/lite) modes with a custom Terser bundler, uvu test suite, and benchmark harness. | . | `[{"at": "package.json:2", "has": "\"name\": \"clsx\""}, {"at": "src/index.js:30", "has": "export function clsx()"}]` |  |  |  |  |  |
| ClassName utility library | funzionalità |  | clsx | Core JavaScript runtime and dual CommonJS/ESM TypeScript declarations exposing full clsx and string-only clsx/lite entrypoints. | src, clsx.d.ts, clsx.d.mts, package.json | `[{"at": "package.json:11", "has": "\"exports\": {"}, {"at": "src/index.js:30", "has": "export function clsx()"}]` |  |  |  |  |  |
| Full clsx module | funzionalità |  | ClassName utility library | Default clsx entrypoint recursively flattening truthy strings, numbers, object keys, and nested arrays into a space-delimited className string. | src/index.js, clsx.d.ts, clsx.d.mts | `[{"at": "src/index.js:1", "has": "function toVal(mix)"}, {"at": "src/index.js:30", "has": "export function clsx()"}]` |  |  |  |  |  |
| Lite clsx module | funzionalità |  | ClassName utility library | Lightweight clsx/lite entrypoint joining only truthy string arguments and ignoring all non-string values. | src/lite.js, clsx.d.ts, clsx.d.mts | `[{"at": "src/lite.js:1", "has": "export function clsx()"}, {"at": "package.json:22", "has": "\"./lite\": {"}]` |  |  |  |  |  |
| Distribution bundler | altro |  | clsx | Custom Node.js build script (bin/index.js) that reads src/index.js and src/lite.js, transforms ESM into CommonJS and UMD variants, minifies with Terser, and prints gzipped byte sizes. | bin | `[{"at": "package.json:42", "has": "\"build\": \"node bin\""}, {"at": "bin/index.js:43", "has": "function bundle(file, entry)"}]` |  |  |  |  |  |
| Unit and compatibility test suite | altro |  | clsx | uvu test suite verifying full clsx behavior, clsx/lite string-only filtering, and drop-in compatibility with classnames using the esm loader. | test | `[{"at": "package.json:43", "has": "\"test\": \"uvu -r esm test\""}, {"at": "test/index.js:8", "has": "test('exports', () => {"}]` |  |  |  |  |  |
| Benchmark suite | altro |  | clsx | Standalone Benchmark.js harness comparing local built clsx and clsx/lite bundles against published clsx 1.1.0, classnames, and classcat. | bench/index.js, bench/package.json | `[{"at": "bench/index.js:8", "has": "function bench(name, ...args)"}, {"at": "bench/package.json:4", "has": "\"benchmark\": \"^2.1.4\""}]` |  |  |  |  |  |
| CI automation | altro |  | clsx | GitHub Actions workflow installing dependencies, building dist bundles, running uvu tests across Node.js 8-18, and generating c8 coverage reports on Node.js 18. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:1", "has": "name: CI"}, {"at": ".github/workflows/ci.yml:32", "has": "run: npm run build"}]` |  |  |  |  |  |
| Consuming application | attore | external |  | JavaScript or TypeScript application importing clsx or clsx/lite to construct conditional className strings. |  | `[{"at": "readme.md:22", "has": "import clsx from 'clsx';"}, {"at": "readme.md:95", "has": "import { clsx } from 'clsx/lite';"}]` | readme.md:22, package.json:11 |  |  |  |  |
| Developer | attore | external |  | Maintainer or contributor building dist bundles, executing uvu tests, or running local performance benchmarks. |  | `[{"at": "package.json:42", "has": "\"build\": \"node bin\""}, {"at": "package.json:43", "has": "\"test\": \"uvu -r esm test\""}]` | package.json:42, bench/index.js:8 |  |  |  |  |
| dist output directory | filesystem | external |  | Gitignored dist/ output directory holding minified ESM, CommonJS, and UMD bundle files produced by bin/index.js. |  | `[{"at": "bin/index.js:44", "has": "fs.existsSync('dist') \|\| fs.mkdirSync('dist');"}, {"at": "bin/index.js:19", "has": "fs.writeFileSync(file, result.code);"}]` | bin/index.js:44, bin/index.js:19, bench/index.js:4 |  |  |  |  |
| Github Actions | servizio o API | external |  | GitHub Actions CI platform executing the Node.js 8-18 build, test, and coverage matrix on every push and pull request. |  | `[{"at": ".github/workflows/ci.yml:3", "has": "on: [push, pull_request]"}, {"at": ".github/workflows/ci.yml:11", "has": "nodejs: [8, 10, 12, 14, 16, 18]"}]` | .github/workflows/ci.yml:1 | github.actions | provider | continuous integration runner | push and pull request workflow triggers |
| Codecov | servizio o API | external |  | External code coverage platform receiving coverage.lcov reports generated by c8 in the Node.js 18 CI job. |  | `[{"at": ".github/workflows/ci.yml:45", "has": "c8 report --reporter=text-lcov > coverage.lcov"}, {"at": ".github/workflows/ci.yml:46", "has": "bash <(curl -s https://codecov.io/bash)"}]` | .github/workflows/ci.yml:46 | codecov | provider | code coverage reporting service | HTTPS bash uploader script invoked from CI |

## 4. Flows

### Conditional className construction (full mode)

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Consuming application, Full clsx module |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Consuming application | Caller invokes clsx(...inputs) with strings, numbers, objects, or nested arrays |

**Effects**

| node | what |
| --- | --- |
| Full clsx module | Returns a space-delimited className string containing only truthy class tokens |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Consuming application | Full clsx module | variadic strings, numbers, objects, and nested arrays | chiama | src/index.js:30 | export function clsx() |

### String-only className construction (lite mode)

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Consuming application, Lite clsx module |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Consuming application | Caller invokes clsx(...inputs) from clsx/lite with string arguments |

**Effects**

| node | what |
| --- | --- |
| Lite clsx module | Returns a space-delimited className string of truthy string arguments while discarding non-strings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Consuming application | Lite clsx module | variadic string arguments | chiama | src/lite.js:1 | export function clsx() |

### ESM, CJS, and UMD bundle build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Distribution bundler, Full clsx module, Lite clsx module, dist output directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Developer runs npm run build (node bin) |

**Effects**

| node | what |
| --- | --- |
| dist output directory | Minified ESM, CommonJS, and UMD bundles written under dist/ with gzip sizes logged to stdout |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Distribution bundler | npm run build invocation | attiva | package.json:42 | "build": "node bin" |
| 2 | Full clsx module | Distribution bundler | ESM source text of src/index.js | legge | bin/index.js:69 | bundle('src/index.js', '.'); |
| 3 | Lite clsx module | Distribution bundler | ESM source text of src/lite.js | legge | bin/index.js:71 | bundle('src/lite.js', './lite'); |
| 4 | Distribution bundler | dist output directory | minified ESM, CommonJS, and UMD bundle files (clsx.mjs, clsx.js, clsx.min.js, lite.mjs, lite.js) | scrive | bin/index.js:19 | fs.writeFileSync(file, result.code); |

### Unit and compatibility test execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Unit and compatibility test suite, Full clsx module, Lite clsx module |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Developer runs npm test (uvu -r esm test) |

**Effects**

| node | what |
| --- | --- |
| Unit and compatibility test suite | Assertions verify clsx exports, input coercion, classnames compatibility, and clsx/lite string filtering |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Unit and compatibility test suite | uvu test runner invocation with esm loader | attiva | package.json:43 | "test": "uvu -r esm test" |
| 2 | Unit and compatibility test suite | Full clsx module | unit and classnames compatibility test inputs | chiama | test/index.js:4 | import * as mod from '../src'; |
| 3 | Unit and compatibility test suite | Lite clsx module | string and non-string test inputs | chiama | test/lite.js:4 | import * as mod from '../src/lite'; |

### Local performance benchmark comparison

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Benchmark suite, dist output directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Developer runs node bench/index.js after building dist/ |

**Effects**

| node | what |
| --- | --- |
| Benchmark suite | Throughput comparisons printed for clsx, clsx/lite, clsx 1.1.0, classnames, and classcat |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Benchmark suite | Benchmark.js suite execution | attiva | bench/index.js:8 | function bench(name, ...args) |
| 2 | dist output directory | Benchmark suite | compiled CommonJS bundles ../dist/clsx and ../dist/lite | legge | bench/index.js:4 | const clsx = require('../dist/clsx'); |

### Continuous integration matrix and coverage upload

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, CI automation, Distribution bundler, Unit and compatibility test suite, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Push or pull request triggers .github/workflows/ci.yml across Node.js 8, 10, 12, 14, 16, and 18 |

**Effects**

| node | what |
| --- | --- |
| Codecov | LCOV coverage report generated by c8 on Node.js 18 uploaded to Codecov |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CI automation | workflow run across Node.js 8-18 matrix | attiva | .github/workflows/ci.yml:6 | test: |
| 2 | CI automation | Distribution bundler | npm run build step | chiama | .github/workflows/ci.yml:32 | run: npm run build |
| 3 | CI automation | Unit and compatibility test suite | npm test (Node <18) and c8 --include=src npm test (Node >=18) | chiama | .github/workflows/ci.yml:39 | run: c8 --include=src npm test |
| 4 | CI automation | Codecov | coverage.lcov report uploaded via Codecov bash uploader | scrive | .github/workflows/ci.yml:46 | bash <(curl -s https://codecov.io/bash) |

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
| npm-package | bench | bench/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clsx | . | npm | package.json |  | javascript, typescript | `[{"tool": "node", "version": ">=6", "declared_in": "package.json:39"}]` | esm, javascript, node, npm, terser, typescript, uvu |
|  | bench | npm | bench/package.json |  | javascript |  | benchmark, javascript, node, npm |

## 7. Edges between modules

| kind | from | to | declared_in | at |
| --- | --- | --- | --- | --- |
| relative-require | bench | clsx | bench/index.js:4, bench/index.js:6 | bench/index.js:4, bench/index.js:6 |

## 8. External services and projects

| type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- |
| servizio o API | .github/workflows/ci.yml:1 | github.actions | .github/workflows/ci.yml:6 |  |
| servizio o API | .github/workflows/ci.yml:46 | codecov | .github/workflows/ci.yml:46 | https://codecov.io/bash |

## 9. Entry points

### library

| module | export | symbol | at |
| --- | --- | --- | --- |
| clsx | . | src/index.js::clsx | src/index.js:30 |
| clsx | ./lite | src/lite.js::clsx | src/lite.js:1 |

### build_script

| module | symbol | at |
| --- | --- | --- |
| clsx | bin/index.js::bundle | bin/index.js:43 |

### benchmark

| module | symbol | at |
| --- | --- | --- |
| bench | bench/index.js::bench | bench/index.js:8 |

### test

| kind | module | at |
| --- | --- | --- |
| unit | clsx | test/index.js:8 |
| unit | clsx | test/lite.js:8 |
| unit | clsx | test/classnames.js:9 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | to | what | at | url | caller |
| --- | --- | --- | --- | --- | --- |
| GET | codecov | Download and execute the Codecov bash uploader script to submit coverage.lcov | .github/workflows/ci.yml:46 | https://codecov.io/bash | .github/workflows/ci.yml:46 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| dist_bundles | Minified ESM, CommonJS, and UMD bundle files written to dist/ by bin/index.js | bin/index.js:44, package.json:15 | filesystem | bin/index.js::write | bench/index.js:4, bench/index.js:6 |
| coverage_lcov | Temporary LCOV coverage report generated by c8 in CI and uploaded to Codecov | .github/workflows/ci.yml:45 | filesystem | .github/workflows/ci.yml:45 | .github/workflows/ci.yml:46 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| .github/workflows/ci.yml:48 | CODECOV_TOKEN | .github/workflows/ci.yml:48 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | runner | scope | also_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | clsx | . | npm, install | ci | dichiarato | .github/workflows/ci.yml:25 | run: npm install | Install clsx devDependencies (esm, terser, uvu) before building and testing in CI. | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:14"}]}` | not measured |  |  |  |  |  |
| prepares | clsx | . | npm, install, -g, c8 | ci | dichiarato | .github/workflows/ci.yml:29 | run: npm install -g c8 | Install c8 globally on Node.js 18+ in CI to collect V8 test coverage. | `{"tools": [{"name": "node", "at": ".github/workflows/ci.yml:14"}]}` | not measured |  |  |  |  |  |
| builds | clsx | . | npm, run, build | ci | dichiarato | .github/workflows/ci.yml:32 | run: npm run build | Build minified ESM, CommonJS, and UMD dist bundles in CI. |  | not measured | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:25"}]` |  |  |  |  |
| builds | clsx | . | node, bin | project | dichiarato | package.json:42 | "build": "node bin" | Execute bin/index.js to generate minified ESM, CommonJS, and UMD bundles under dist/. | `{"tools": [{"name": "node", "at": "package.json:39"}]}` | not measured |  |  |  |  |  |
| tests | clsx | . | npm, test | ci | dichiarato | .github/workflows/ci.yml:35 | run: npm test | Run the uvu unit and classnames compatibility test suite in CI on Node.js versions below 18. |  | not measured | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:25"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/ci.yml:32"}]` | uvu | unit | package.json:43 | npm test supplies node_modules/.bin on PATH and runs the declared uvu -r esm test script. |
| tests | clsx | . | c8, --include=src, npm, test | ci | dichiarato | .github/workflows/ci.yml:39 | run: c8 --include=src npm test | Run the uvu test suite under c8 coverage instrumentation in CI on Node.js 18+. |  | not measured | `[{"root": ".", "argv": ["npm", "install"], "declared_in": ".github/workflows/ci.yml:25"}, {"root": ".", "argv": ["npm", "install", "-g", "c8"], "declared_in": ".github/workflows/ci.yml:29"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": ".github/workflows/ci.yml:32"}]` | uvu | unit |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CODECOV_TOKEN | Codecov upload token supplied from GitHub Actions secrets to submit coverage.lcov on Node.js 18+. | yes |  | tests | .github/workflows/ci.yml:48 | no | CI coverage upload to Codecov |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:48", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation, license, editor/git configuration, GitHub funding config, and benchmark browser screenshot files (readme.md, license, .editorconfig, .gitignore, .github/FUNDING.yml, bench/readme.md, bench/chrome.png, bench/firefox.png, bench/safari.png) | Documentation, MIT license notice, editor/VCS configuration, GitHub Sponsors metadata, and static benchmark result screenshots rather than executable components. |

### Of the graph

| what | class |
| --- | --- |
| routes is empty because clsx is a pure JavaScript/TypeScript utility library with no HTTP server, routes, or web interface. | no_http_routes |
| package.json exports (dist/clsx.mjs, dist/clsx.js, dist/clsx.min.js, dist/lite.mjs, dist/lite.js) and bench/index.js relative requires (../dist/clsx, ../dist/lite) target gitignored build artifacts generated by bin/index.js. | gitignored_build_outputs |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | clsx has no user login or authentication | clsx is a stateless JavaScript/TypeScript utility library with no user accounts, sessions, or interactive interfaces. | no_login |
| clsx | clsx is a library package and is not started directly | package.json exports library entry points (clsx and clsx/lite) with no server, CLI binary, or application runtime to start. | not_started |
| clsx | No debug configuration or inspect script is declared for clsx | The repository declares no .vscode/launch.json or node --inspect script, and clsx is a library with no local start command. | no_debug |
| clsx | CI coverage reporting commands outside the five command kinds: c8 report --reporter=text-lcov > coverage.lcov and bash <(curl -s https://codecov.io/bash) (.github/workflows/ci.yml:45-46) | Formatting LCOV reports and uploading coverage metrics to Codecov fall outside tests, starts, builds, prepares, and debug. | other_kind |
| bench | No unit or integration tests in bench/ | bench/ contains only a Benchmark.js performance comparison script (bench/index.js), its manifest (bench/package.json), documentation, and browser screenshots. | no_tests |
| bench | bench is a one-off benchmark harness rather than a started application or service | bench/package.json declares no start or script entries; bench/index.js is a Benchmark.js comparison script requiring ../dist/clsx and ../dist/lite. | not_started |
| bench | No debug configuration is declared for bench | bench/ declares no launcher or debug script and is not a started service or application. | no_debug |
| bench | The manual Node.js performance benchmark is outside the five lifecycle command kinds. | bench/index.js compares local dist/ bundles with published packages. It needs the root build and the dependencies declared separately in bench/package.json. | other_kind |
