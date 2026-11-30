# Brief: the reference files of one complete real case

You write the reference ("gold") files of one real project of the corpus: what Daodan should give for it once
finished. They are written by reading the project's source, never by running Daodan on it: Daodan's output will be
scored against them and they are training data, so a wrong fact is worse than a gap.

Your prompt gives `CASE` (the folder's name without `real-`), `ROOT` (a checkout of the project at the commit of
its `source.json`), the commit and what the project is. The folder is
`D:\Projects\daodan\benchmarks\project-model\fixtures\real-CASE\`: you write there exactly three files,
`system.json`, `graph.json` and `commands.json`, and nothing else anywhere.

The source is the only authority: you write the best map of the project there can be, as it is, not as any earlier
file says. `expected.json` in that folder is an older list of units, frameworks and services: you may open it as a
checklist, never to agree with it, and you need not report where it differs.

On a large project the lists of `graph.json` stay complete for the entry points; where joined callers or regular
entries would run to many hundreds, say in `gaps`, with counts, what you did not enumerate.

## Hard rules (no exception)

1. Read only. Never run the project's code: no build, install, test, script, dev server, package manager or
   interpreter on any file of `ROOT`. Use Read, Grep, Glob and read-only shell commands (`ls`, `git ls-files`, `wc`,
   `git log`, `git show`). No network.
2. Change nothing under `ROOT`. Do not commit, stage or push anything in any repository.
3. Never open or cite a file of secrets (a `.env` that is not a template, keys, keystores); never copy a token, key
   or password. Cite the code or the configuration that names the variable. The one exception is the names of the
   variables of a tracked file of values, taken as `commands-brief.md` says.
4. Do not read results of Daodan or earlier maps: nothing under a `results/` folder of
   `D:\Projects\daodan\benchmarks`, no `daodan_premap_corpus.json`, no `.daodan` or `.codebase-map` folder. From
   the Daodan repository you read only the files the three briefs name, and `daodan/data/service-registry.json` to
   look up the `registry` id of an external service (search it, do not read it whole).
   No password is printed either, even into your own session: before reading a configuration, compose, CI, seed or
   test-helper file, list its secret lines with
   `grep -nEi 'passw|pwd|pass[:=]|secret|token|credential|auth|[a-z]*[-_.]?key|beacon|dsn|://[^ ]*@' FILE | sed -E 's/^([0-9]+:[^:=]*[:=]).*/\1 ***/; t; s/^([0-9]+:).*/\1 (masked)/'`, then read the
   rest with Read and offsets that leave those lines out.
5. Do not delegate to other agents.
6. The only programs you may run are the two checkers below (they only open files) and that listing of names.

## The three files, in this order

1. `system.json`: the system map with its flows. Follow [`reference-brief.md`](reference-brief.md) whole, with the
   files it lists under «Format». Add the top-level fields `"commit"` and `"made"` (today's date); `"case"` is `CASE`.
   Checker, until `problems` is empty: `python D:\Projects\daodan\benchmarks\system-map\reference.py check OUT ROOT`.
2. `graph.json`, schema `daodan/real-graph-expected/v1`: what the eight steps give below the map. Its top-level
   fields are a closed set: `schema`, `case`, `modules` (name, root, tool, manifest, lockfile, languages,
   toolchains, technologies; `name` is `null` where the manifest declares none, and everything that names that module,
   in the graph and in the commands, uses its `root`), `module_edges`, `externals`, `entry_points` (by kind: `route`, `page`, `action`,
   `main`, `scheduled`, `event`, `test`, …), `routes` (each route joined to its callers by method and path),
   `external_calls`, `stores` (who writes, who reads), `config`, `gaps`. The format is that of the written
   references: read, for the shape only (the keys and two or three entries of each list),
   `..\project-model\fixtures\real-microblog\graph.json` and `..\project-model\fixtures\real-next-subscriptions\graph.json` (a front
   end), and the docstring, `shape` and `cited` of `real_references.py`. Beyond the common fields a graph adds what
   its framework asks (a generated client between pages and routes, form actions, hooks, jobs): say which in your
   report. Every string under a field of `real_references.PLACES` is a `path`, a `path:line` or a `path::Symbol`.
3. `commands.json`: follow [`commands-brief.md`](commands-brief.md) whole.

Checker of `graph.json` and `commands.json`, until it prints `ok`:
`python D:\Projects\daodan\benchmarks\system-map\real_references.py CASE ROOT`.

## How to work

Inventory first (`git ls-files` by folder, manifests, entry points, routers, navigation, models, CI workflows,
compose and Docker files, debug configurations), then the three files in order. Write each file early and grow it,
keeping it valid JSON (UTF-8 without BOM). Every name and every sentence you write is in English, whatever the
language of the project; only the words of Daodan's closed lists stay as its code has them.
Locate with Grep and read only what decides a name, a cut or a citation. On a large project the map goes as deep as
the briefs ask and no deeper: a leaf is a screen, a group of routes, a job, an entity, a store, never a symbol.

## Second reading

The checkers prove that a cited line exists and holds its text, not that a flow, a route or a label is right. A case is
read a second time by someone who did not write it, with the same hard rules. The three files are then a draft, not
a fact:

1. Before opening them, make your own inventory from `ROOT`: parts, screens, groups of routes, jobs, stores, external
   services, and the files that declare commands, variables and logins. Compare it with the files: what is missing?
2. Re-read in the source every flow, arrow by arrow: does each step happen, in this direction, carrying only what it
   says; does the flow reach its outcome? On a large project (over 1,000 tracked files) every flow of the product, and
   a third of the others.
3. Re-read every route with its callers (a third of them where they are over 60), every command, every variable
   marked `secret` or `required`, every login, every gap (is the explanation true?), and every `proposal` (do its
   `rests_on` lines give it?).
   The technologies of a module are all those its manifests and code show: an earlier writer may have left some out only
   to agree with `expected.json`.
4. Correct the files, changing only what the source contradicts or what is missing; a modelling choice that the briefs
   allow stays. Both checkers clean at the end.

The report of a second reading lists each correction in one line (file, what was wrong, the line of `ROOT` that
shows it), how many flows, routes, commands, variables and logins were re-read out of how many, how many of them were
wrong, and what stays in doubt.

## Your report (short, plain text)

- Counts: nodes, flows, arrows; modules, routes, joined callers, external calls, stores, gaps of the graph; commands
  by `kind` and by `source`; gaps of the commands by class.
- The last output of each checker.
- Fields you added beyond the briefs, and where a brief did not fit this project.
- Roughly how many files of `ROOT` you opened, and anything you could not verify.
