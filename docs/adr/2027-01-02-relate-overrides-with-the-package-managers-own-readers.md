# Relate overrides with the package managers' own readers

- **Status:** Accepted
- **Date:** 2027-01-02

## Context

A project can ask for another release of a package that some dependency brings: `overrides` of npm and Bun, `overrides`
of pnpm, `resolutions` of Yarn. A map that ignores the rule loses the link between the shop and the release it chose. One
that guesses it invents a dependency. Which request a rule changes depends on the order of the rules, on nested keys, on
the range that was asked for and on where each copy sits. Each package manager decides it in its own way.

Daodan had written npm's choice again by hand, over a comparison of ranges of its own. Against npm's published class it
missed places in the 14 projects that had shown the loss, and gave wrong ones on random projects.

**Example.** The shop asks for `paint` 1 and overrides the `color` of `paint` with 2. The lockfile has `color` 2.1 under
`paint` and 1.5 at the root. Only the first is there because of the rule.

## Decision

- Mercury alone relates a rule to the lockfile, in `mercury/src/rules/spec/nodejs/`. For npm it builds npm's own tree
  with the classes of `@npmcli/arborist`, in memory (`npmTree.ts`). For pnpm, Yarn and Bun it reads the keys with the
  parsers that pnpm and Yarn publish, and follows the order that each one documents (`overrides.ts`, `lockfiles.ts`).
- Whether npm ran with `--legacy-peer-deps` comes from the lockfile alone ([how](../upstream-gaps.md#node-override-selectors)).
  `.npmrc` is made to hold credentials and [never reaches Mercury](2026-12-30-collect-files-from-one-register-its-consumers-declare.md).
- Python checks what Mercury gives and passes it on (`_override` in `daodan/core/mercury.py`). It matches no rule again.
- A rule stays a constraint. A release is linked to it only where the lockfile proves it. Any other rule is a gap,
  `override_unresolved` or `override_inactive`, with its cause.
- A linked release belongs to the units built from the manifest that holds the rules (`technologies.py`), of any kind.
  Another unit in the same folder gets nothing from it. Where no model names those units, the ones that hold the folder
  get it, as before.

## Alternatives considered

- The join written by hand, corrected: each release of npm changes it, and the errors above were not visible in its tests.
  A corrected one found 108 pairs of a rule and a release on 17 real projects. npm's classes find them all, and 10 more.
- The public class `Arborist`: it reads the folder from the disk and brings npm's installer, with the code that runs scripts.
- `npm explain` or `npm query` on the host: another process on the project's files. In the container npm already gives
  its tree in step 4, and this reading must work without a container.
- The release at the top of `node_modules` for each name in `overrides`, as the earlier reader did: 2 of 82 releases were
  wrong, and the rule could govern none of them.

## Consequences

- The archive holds one more package of npm and its parts, 562 KB of the bundle, with their licences in
  `mercury/licenses/npmcli-arborist.txt`. Arborist's internal files have no promise of stability: the version is pinned,
  and `npmPairs.test.ts` compares the tree with npm's public class and with its recorded answers at each change.
- npm's code has no limit of its own, and some small files take it hours. Node stops it after 60 seconds for a whole scan
  (`node:vm`), and the gap says so. An estimate of the work, tried first, missed two kinds of such files.
- The rules share the [room of all the lockfiles](2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md#consequences) of a
  project, and have 1 MiB of text among themselves. A manifest whose rules do not fit gives none, and the gap names it.
- The answer is that of npm 12.2.3. An older npm can treat some nested rules in another way
  ([how many](../upstream-gaps.md#node-override-selectors)).
- A unit of Maven, Gradle or Ruby that runs npm in its folder has no recorded link with npm's packages. The link belongs
  to the step that reads that build, and is a declared gap.
- The other packages of a lockfile still reach every unit that shares the folder, as before.

## Evidence

- [Replay of the 82 associations](../../benchmarks/mercury-kiri/README.md#node-overrides)
- [41 projects written for npm](../../mercury/benchmarks/npm-overrides.json) and the
  [comparison](../../mercury/src/rules/spec/nodejs/npmPairs.test.ts) with its answers
- [181 lockfiles written by pnpm and Yarn](../../mercury/benchmarks/README.md#the-answers-of-pnpm-and-yarn) with their answers
- [Version support](../upstream-gaps.md#node-override-selectors)

## Related

- [Maintain file recognition and dependency extraction together in Mercury](2026-12-31-maintain-mercury-manager-and-reader-sources.md)
- [Read lockfiles with OSV-SCALIBR's readers inside Mercury](2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)
