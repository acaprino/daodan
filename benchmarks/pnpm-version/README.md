# Which pnpm a project asks for

## Question

Among the projects of `examples/` with a `pnpm-lock.yaml` at the root, how many declare their pnpm where Corepack
does not read it? The restore is `corepack pnpm install`, and Corepack reads only `packageManager` and
`devEngines.packageManager`: without them it gives the latest pnpm.

## Component

`pnpm` in `daodan/core/preparation/node.py`, which picks the pnpm of a restore folder: a Corepack declaration first,
then an exact `engines.pnpm`, then the lockfile format (`pnpm_lock_version`) through the table `PNPM_LINES`. The
decision is in
[Let the lockfile format bound a pnpm the project does not declare](../../docs/adr/2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md);
the row of `PNPM_LINES`, with when it is removed, is in the register of
[`docs/upstream-gaps.md`](../../docs/upstream-gaps.md).

## Method

Static count (`count.py`). For each project, from the root `package.json` and `pnpm-lock.yaml` at the commit of
`examples/<case>/source.json`, read as data from `raw.githubusercontent.com` (nothing of a project runs):
`packageManager`, `engines.pnpm`, `devEngines.packageManager`, `lockfileVersion`. A project's case is the first that
holds:

- `named`: `packageManager` is there, and Corepack reads it;
- `engines`: only `engines.pnpm`;
- `old_lockfile`: nothing declared, and a lockfile the latest pnpm does not read (a format other than 9, `READS` in
  `count.py`);
- `default`: nothing declared, and a lockfile it reads.

```sh
python benchmarks/pnpm-version/count.py
```

It writes [`results.json`](results.json).

Measure in the container: `modal run benchmarks/ui-flows-auth/modal_measure.py --only solid-hackernews` restores and
starts the project with the pnpm the table chooses. Modal is no longer used: the command waits for its
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

## Decision rule

- **A.** An exact version in `engines.pnpm` without `packageManager` in at least 2 projects: Daodan passes it to
  Corepack.
- **B.** `old_lockfile` in at least 2 projects: Daodan chooses the pnpm from the lockfile format.
- Under the threshold the case stays a gap with its cause.
- **Container.** The table stays if the measured project passes the restore with the pnpm it chooses.

## Result

Static count, measured on 2026-12-09, results file [`results.json`](results.json): 238 projects, 30 with a
`pnpm-lock.yaml` at the root.

| Case | Projects |
| --- | --- |
| `named` | 23 |
| `default` | 3: `astro-paper`, `bluesky-social-app` (`devEngines.packageManager`, which Corepack reads), `pot-desktop` |
| `old_lockfile` | 3: `next-subscriptions`, `qwik-city-movies`, `solid-hackernews` (all `lockfileVersion` 6.0) |
| `engines` | 1: `umami` (`12.3.4`) |

- **A does not pass:** one project. The exact `engines.pnpm` is read all the same; the ADR says why.
- **B passes:** three projects. The table of that day, `PNPM_LOCKS`, mapped lockfile format 6 to pnpm 8. Today's
  `PNPM_LINES` maps it to pnpm 9, which reads it too.

Container, measured on 2026-12-10 at Daodan commit `cd59197`, run `48496538301` of the workflow `modal.yml`, since removed (`measure`); no
results file of this run is kept in the repository:

- `solid-hackernews`: the restore does not end in `restore_failed` (`ERR_PNPM_BROKEN_LOCKFILE`), every phase
  exits with 0 and the app is explored (17 presses, 15 `navigated`). **The table stays.**

The committed [`measure.json`](../ui-flows-auth/measure.json) of `ui-flows-auth` (run `48730594377` of `modal.yml`,
2026-12-11, Daodan commit `8c57f8a`) holds two of the three `old_lockfile` projects, and neither row has a
`restore_failed` gap: `qwik-city-movies` is explored (18 presses, 7 `navigated`), `solid-hackernews` has 0 presses and
stops after the restore, at `app_not_started`.

Container, measured on 26 December 2026 on GitHub Actions: `next-subscriptions` is refused by pnpm 12.31.0
(`ERR_PNPM_BROKEN_LOCKFILE`, run `51961158460`) and restored by 9.15.9, the pnpm `PNPM_LINES` chooses (run
`51963794973`). [Method and result](../tool-coverage/version-support.md#nextjs-14-15-and-16). **The line stays.**

## Limits

- Not measured: lockfiles outside the root, and whether a range in `engines.pnpm` accepts the latest pnpm.
- Not measured: whether `umami` passes `ERR_PNPM_UNSUPPORTED_ENGINE` with the version of its `engines.pnpm`.
- `solid-hackernews` and `qwik-city-movies` were restored with pnpm 8 only, the choice of that day.
- In the container run `solid-hackernews` served almost only the files of `public/`, not its screens; the cause is
  not verified.
