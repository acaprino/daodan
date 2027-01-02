# Changelog

One section per release, newest first: `## <version>` and what changed for whoever uses the app. The section of the
version the files hold is the release's notes on GitHub; the pull request into main is refused without it.

## 0.2.2

- A folder that you analyze can no longer make Git start a program on your computer. Versions up to 0.2.1 read the folder's own Git configuration, which can name one. A repository that you clone does not carry that configuration, unless the project keeps a whole Git repository among its files and you analyze that inner folder.
- Git downloads nothing by itself while Daodan reads a folder. If you analyze a partial clone with a sparse checkout (`git clone --filter=blob:none --sparse`), Git may then not know which files it ignores. Daodan says so and starts nothing in the container. Run `git status` once in that folder and analyze it again.
- A password in an address (`https://user:password@…`, `ssh://`, `git+ssh://`) no longer reaches the map when a project writes it on a line of `requirements.txt` that pip refuses, or gives the address as a workspace member, as the path of a dependency or as the version of a package. Neither does a password that a command in a `Procfile` or in `devcontainer.json` sets before a program, or with `env`, `export` or `sh -c`, under a name that ends with a word such as `PASSWORD`, `TOKEN` or `KEY`.
- The map can still show a password written after the name or the version of a package in `requirements.txt`, `setup.py` or `pyproject.toml` (`acme==1.0 password=…`), given to a command as an option or an argument, set under another name (`SECRET_KEY_BASE`), written as the default of `${localEnv:NAME:…}` in an option, in an address without a scheme (`user:password@host/…`), in the name of a Compose or Kubernetes image or of a Dev Container feature, or alone in the place of a version.
- Maps made with 0.2.1 or earlier can hold such a password. Choose the branch again: Daodan reads the project again and writes the map without it. The journals of the analysis and the earlier revisions of the project file (`project.daodan`) keep it. If you shared them, change the password. To remove them, close Daodan, delete the project's folder in `~/.daodan/app/repositories` and analyze it again. This also deletes the names and descriptions that you wrote.
- The version overrides of npm, pnpm, Yarn and Bun projects follow each package manager's own rules, and the map links each one to the locked releases it chose. An override that has no effect, or that the lockfile does not prove, is named in the gaps with what to do.
- A project with an `npm-shrinkwrap.json` is installed with an npm that reads it. npm 12 no longer does: where a project asks for that npm, the gaps propose to rename the file.

## 0.2.1

- C# calls to overloaded extension and generic methods point to the overload the compiler picks. The map no longer marks them as uncertain.
- Python projects that use recent NumPy or SciPy no longer block the call analysis. Where the packages' types still stop it, Daodan reads the project again without them and says the result is partial.
- TypeScript projects with an error in their configuration are indexed with what TypeScript can read, and the error is reported. Nuxt projects get the configuration Nuxt writes.
- When an analyzer fails, is stopped or runs out of time, the map keeps the parts that were finished and says what is missing. Each analyzer has one time limit of four hours.
- Bundled files written on one very long line no longer hold up the map.
- Mercury keeps indirect Go requirements, respects which modules a Go workspace includes, and links npm overrides to the locked copies they change.
- With a model configured, Daodan can ask it about addresses it found but could not assign, and checks the lines each answer cites.
- The desktop app and bundled pages now use Sigrid 0.0.87.

## 0.2.0

- Mercury links more direct dependencies to their locked versions in pnpm and Yarn projects. For uv projects, it follows platform conditions and requested extras when reading dependency paths.
- The codebase map follows addresses across files and reads more host and port settings from configuration and Compose files.
- Kiri reports when connections were observed during a run and identifies gaps in the evidence about their origin.
- The desktop app and bundled pages now use Sigrid 0.0.83.

## 0.1.0

- **Minimum-product milestone verified across all five promises (W0–W4 gates passed at `b01b7dc80`).**
  - **Understands structure:** `15 / 15` inventory controls, `23 / 23` source readings, `72 / 72` incremental edits,
    `3 / 3` interrupted snapshots, `234 / 234` pinned stack controls (`14 / 26` module-level recall with `25` labels
    pending), `45 / 45` repeatable full module maps (`319 / 329` unit recall, `588 / 786` build-link recall,
    `21,534 / 21,825` file owners), `5 / 5` routes and `3 / 3` listeners (Next.js `< 15.5.0` pages stay `0 / 3`).
  - **Runs safely in Kiri:** `5 / 5` five-project pilot repositories complete inside isolated Kiri containers with
    `0` host-execution breaches (`354 / 354` host traps clean, `10 / 10` Kiri smoke checks) and `0` unauthorized
    network approvals. Automatic `base-1` without a model or user secrets verifies `3 / 15` test suites and `1 / 6`
    launches (`4 / 6` observed; `1` active desktop press on NormCap), with the cause stated for every remaining target.
  - **Shows a real flow (guided proof):** `2 / 2` complete gesture → handler → stored-effect chains on Linkding and
    Robot Shop with `2 / 2` paired negative controls (`0 / 2` spurious effects); these proofs use benchmark scripts
    rather than unguided exploration.
  - **States uncertainty honestly:** `0 / 20` false certainties on the 20-call panel (`9 / 10` direct static concrete,
    `8 / 20` observed dynamically, `13 / 20` W4 union; `atuin` and `geolibre` dynamic runs stay declared gaps at the
    `3,480 s` limit), `12 / 12` advisory verdicts (npm, PyPI, crates.io), `5 / 5` secret masking and binary PKCS#12
    refusal controls, `39 / 40` labelled secret provider groups (`44 / 116` individual secrets, `0 / 159` false
    positives), `100%` explained structured gaps across candidate runs, and `6 / 6` App / CLI / MCP agreement on
    measured shared requests. Three remaining `xfail` tests (`tests/test_findings_model_tasks.py`, `F10`) belong to W7.
- **Transparent network gateway in Kiri.** Project commands and build tools reach approved public hosts through
  Daodan's proxy with zero per-tool proxy flags or settings files, keeping zero pre-approved hosts and restricting
  port 80 to apt archives.
- **Project toolchain resolution and runtime reliability.** Unversioned tools resolve to the latest compatible stable
  release in Kiri (`mise`, `uv`, Corepack), while constrained Node projects keep their bundled `npm`, Yarn Classic `v1`
  lockfiles use `yarn@1`, and pinned Gradle wrappers keep bundled Temurin JDK 17 (with upward retry when a plugin
  requests a newer JVM).
- **Start dialogue, encrypted vault, start recipes, Kubernetes starts and password-protected `.daodan` copies.**
  The App can ask in conversation for missing startup variables and web login credentials, store them in a
  password-encrypted vault, save password-protected `.daodan` copies, preview start recipes, read Kubernetes manifest
  starts, and use configured AI profiles across non-mechanical steps. These additions are shipped unmeasured beyond
  the `D16.4` secret-channel checks (`11 / 11` channels with `0 / 11` clear-text leaks).
- **Viewer and Windows desktop packaging.** The viewer uses Sigrid 0.0.73 and the Windows desktop zip bundles Mukade
  0.1.22. The Windows release workflow runs the automated WebView2 window-recovery check alongside `test_daodan_desktop.py`.

## 0.0.7

- The graph reads at a glance. In the map and the App, each item and open group takes the colour of its nature,
  each relation the colour of its family, and a key under the graph names every colour.
- The viewer uses Sigrid 0.0.64. Choosing a flow keeps all its steps in view, the sidebar's collapse button sits on
  the account row, and headers, search fields and trees share one navigation column. The viewer shows observed steps,
  incomplete sources and recovery advice. The Windows app bundles Mukade 0.1.19.
- Senior Review has a Rust specialist. Reviewers cite calls that the map run actually executed, check unit and
  scale errors and twenty common web attacks, and an uncertain verdict names the fact that would decide it.
- Before restoring npm dependencies, Daodan refuses a release that the local catalog marks as known malware.
  An ordinary vulnerability never blocks the restore.
- Daodan finds more modules and declarations: Python `setup.py` and uv workspaces, Maven aggregators, Docker
  Compose, pip in Dockerfiles and CI steps, Xcode, Nix, SwiftPM, MSBuild and CocoaPods. Stack recognition also
  finds Sass, PostCSS, Radix UI, FFmpeg, jsdom, Uvicorn, reqwest and Google Fonts. Bundled libraries, stylesheets and
  scripts stay visible to stack recognition and security, and an analysis no longer stops when a project starts
  from an image.
- Exploring a Qt or GTK desktop app waits for the app to handle each press instead of a fixed pause, and says
  whether the press was delivered and its effect observed.

## 0.0.6

- Senior Review follows dependency changes to the code that uses them. A manifest-only change can now
  bring in a specialist for an affected view, even when the view itself did not change.
- React reviews check which providers are available when an error or loading screen replaces a component.
- The README now shows the app, introduces the map and lists 14 capabilities before the Robot Shop walkthrough.
- The browser release test checks all six app views, including Esplorazione between Codice and Motore.

## 0.0.5

- Follow a flow as you change graph filters or expand groups. The detail panel now follows the current view.
  The desktop app can reopen the selected project after its local server restarts in the same window.
- When reviewing a whole project with a complete, up-to-date map, Senior Review groups related code by flow
  and lets reviewers trace calls and data across files. The review page masks secrets in quoted source.
- Daodan recognizes more credentials in YAML settings and database connection strings.
- A module can still start for observation when its tests fail. Daodan marks that start as unverified.
- When you omit the target in `daodan snapshot diff`, Daodan compares the saved run with its own project tree.
- Try the Robot Shop map from the README. Trace a cart update to the storefront and see what to check
  before shipping an app built with a coding agent.

## 0.0.4

- Open a field's history to see which file, tool or model supplied its value. Record why you changed it and
  review command and network activity separately from project revisions.
- Publishing a snapshot through MCP or the command line now records a project revision. The result tells you
  separately whether the snapshot was published and whether the project revision was saved.
- Follow UI exploration in the App's Esplorazione view and answer requests for missing input as they appear.
  Daodan can also trace Python desktop controls whose callbacks are written as lambdas.
- Choose which private settings a command in Kiri receives through its environment and which it reads from a
  private copy of a project file. MCP source reads hide the contents of private environment files.
- Follow a missing order through the documentation to learn how to read a call path, check its evidence and
  spot gaps. The research index links the notes to the components they inform.

## 0.0.3

- Open the analysis plan and the code graph directly from Panoramica. Search the plan for an action, inspect its
  dependencies and jump to its step. When a saved project has no plan, Panoramica explains how to get one.
- Follow a relationship from the table to its endpoints in the graph. The overview separates internal and external
  nodes, shows how relationships were established and links to missing information.
- Navigate analysis steps on small screens and jump from a symbol to its source line. Motore shows which model
  receives the question and keeps edits made while saving. The viewer uses Imago 0.0.7 and Sigrid 0.0.34.
- Daodan uses build tools such as Go, Maven, CMake and Meson to identify modules and their dependencies. When a
  build model is unavailable, the analysis reports what it could read from the project files and what is missing.
- Follow test and startup progress for each module, including Python desktop applications. The analysis reports
  blocked launches, missing system libraries and container memory limits alongside the affected step.

## 0.0.2

- Integrated Vago and Mukade CLI engines with MCP tool filtering and desktop bundling, plus live plan preview and progress graph in Analysis.
- Containerized scip-python and stylesheet analyzers via SandboxSession, upgraded Kiri to 0.3.2, and hardened protocol, secret handling, and host program resolution.
- Updated the viewer to Imago 0.0.5 and Sigrid 0.0.26, using Sigrid ResponseStream for engine answers and built-in Italian shell and UI words.

## 0.0.1

- The numbering starts again from 0.0.1: the earlier releases were withdrawn and their downloads are gone.
- The App has five views: Panoramica (the run at a glance: figures, how the relations are proved, the groups most relations
  go through, the flows, where the code is, languages and technologies), Analisi, Grafo, Codice (the files as a tree, the
  source of the one chosen read at the line an evidence, a symbol or a step of a flow names, and its outline) and Motore.
- Grafo: a small map of the whole graph, the perimeter and the face of the nodes behind one button, and every evidence,
  proof and flow a way to its line in Codice.
- Motore: the question and its answer are a conversation, with the operations the answer took and ready questions to start from.
- Mappa: the search, the natures and the view of the nodes on one row, with the face of the nodes and the small map in «Vista»;
  on a phone the whole map is in sight from the start, under two rows of controls.
- A flow chosen on Panoramica opens on Grafo with its details; Codice walks its steps one by one, even two at the same line,
  and offers only the files the run read. A file left out of the reading says why.
- Motore keeps every question of the run in view, and forgets them when another run is chosen.
- One name for each thing (relazioni, cartelle, informazioni mancanti) and one colour for each proof, on Panoramica as in the graph.
- The interface stands on Imago 0.0.3 and Sigrid 0.0.24; in Codice the source fills its pane and scrolls by itself.
