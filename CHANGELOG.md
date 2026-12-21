# Changelog

One section per release, newest first: `## <version>` and what changed for whoever uses the app. The section of the
version the files hold is the release's notes on GitHub; the pull request into main is refused without it.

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
