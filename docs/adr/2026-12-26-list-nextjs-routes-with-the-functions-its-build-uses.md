# List Next.js routes with the functions its build uses

- **Status:** Accepted
- **Date:** 2026-12-26

## Context

**Example.** The shop locks Next.js `14.2.3`. Its three pages exist and `next build` serves them. `next typegen`, the
command Daodan read, does not exist in that release: Next.js takes the word for a folder and stops. The three pages
were missing from the entry points.

`next typegen` has three limits. It exists [since 15.5.0](https://github.com/vercel/next.js/blob/v15.5.0/packages/next/src/bin/next.ts#L387).
It writes a page of the Pages Router without its address. It checks TypeScript only, so a JavaScript page is not named.
Next.js has no other command that lists the routes before a build.

Both `next build` and `next typegen` start from the same list. Next.js makes it before it compiles, with functions of its
own package that find the folders of the two routers, read the files and turn each one into an address. Their names are
the same in the published packages from `14.0.4` to `16.5.3`. Some of them moved to another module, and
`createPagesMapping` became asynchronous and gained `appDir` in 15 and `appDirOnly` in 16. The script passes all the
arguments and awaits the result.

## Decision

[`next_routes.mjs`](../../daodan/core/entry_points/next_routes.mjs) runs in Daodan's container, in the folder of the
module, and asks the `next` the project installed for that list. It gives each page and route handler of both routers its
address and its file. No rule on a file name is Daodan's.

- **`next typegen` stays**, for the layouts and for the pages when the functions do not answer. The gap then says that
  the list may lack the JavaScript files.
- **The script checks each function before it calls it.** If one is missing, or takes the arguments of
  Next.js 13.4, it stops with exit 4, and the gap names the function and the version. It never tries a guess.
- **A row needs one file for one address.** Two files the list gives for one address are no row and one gap. `next build`
  was measured to refuse a page in `app/` against one in `pages/`. For two files of the Pages Router (`about.tsx` and
  `about/index.tsx`) the list of Next.js keeps one, which is the row.
- **An API route of the Pages Router answers every method.** Next.js calls its default export whatever the method, so
  the row has the method `*`. The methods Noir reads in the function stay beside it.
- **The record says which versions answered.** `tool_versions` in `entry-points.json` keeps, for each folder, the
  version the project declares, the one its lockfile selects, the one installed and the one that listed the routes, with
  the Node.js that ran it. When the lockfile and the installed version differ, a gap says so.

The manifests that `next build` leaves (`pages-manifest.json`, `app-paths-manifest.json`) are the independent proof, in
[`test_next_versions.py`](../../tests/test_next_versions.py): the addresses of the reader must be the ones of the
build. The product does not read them.

## Alternatives considered

- **Read the manifests of a build.** They need a build that at least compiles, and a project without its services and
  secrets ends it with an error. They name the compiled file: the source file has to be deduced.
- **Deduce the routes from the file names.** It would be a copy of Next.js's own rules, wrong at the first change of
  them.
- **Install a newer `next` only to run `typegen`.** The answer would be the one of a version the project does not use.
- **Leave the routes before 15.5 as a gap.** Next.js itself can answer.

## Consequences

- These functions are not a documented interface: a new release of Next.js can move or change them. The exit 4, the
  fallback and the [cases by version](../../benchmarks/tool-coverage/version-cases.json) are the protection. Every new
  minor of Next.js repeats them ([protocol](../upstream-gaps.md#maintaining-version-support)).
- The script loads the project's `next.config`, as `next typegen` does. It runs only in the container.
- Metadata files (`sitemap.ts`, `icon.png`), rewrites, redirects, the middleware and the locale prefixes are not in the
  list. A `basePath` is told by a gap and not added to the addresses.

## Evidence

[Cases and results by version](../upstream-gaps.md#nextjs) · [Reader tests](../../tests/test_codebase_map_premap_nextjs.py) · [Proof in a real container](../../tests/test_next_versions.py)

## Related

- [Find entry points with each framework's own tool first and Noir on every project](2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md)
- [Record version support by operation](2026-12-26-record-version-support-by-operation.md)
