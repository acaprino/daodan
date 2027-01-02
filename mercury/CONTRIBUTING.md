# Contributing to Daodan's stack recognizer

Work in `mercury/` on Daodan's `develop` branch. For changes from the original project, follow
[Updating the stack recognizer from Specfy](../docs/upstream-gaps.md#updating-the-stack-recognizer-from-specfy).
Retain the [Specfy MIT license](./LICENSE) and the attribution in the [README](./README.md).

## Build and verification

The [stack analyzer workflow](../.github/workflows/mercury.yml) runs the build and tests on GitHub Actions.
Keep dependency installation, compilation, linting and tests off the maintainer's machine. Review the run for
the exact commit that changed the recognizer. Use its `mercury` artifact for
`daodan/data/mercury.tgz` as described in the update guide. An archive packed by hand can carry other files.
The module ships with Daodan and has no separate npm release.

The workflow also compiles [`scalibr/`](./scalibr/main.go), a Go program, into `scalibr/readers.wasm.gz`. Git ignores that
file. Without it the tests of the lockfiles fail with the reason `parser`: take it from the archive of a run's artifact.

## Add a rule

1. Pick a category in [`src/rules/`](./src/rules) and add a unique ID to
   [`AllowedKeys`](./src/types/techs.ts).
2. Register the rule in its category file and include its import in the category's `index.ts`.
   [Prebuild](./src/scripts/prebuild.ts) regenerates those indexes in sorted order except for `spec/`.
   It also generates `src/common/techs.generated.ts`.
3. Add a positive example and a nearby case that should stay unmatched. Update the
   [registered technology snapshot](./src/rules/__snapshots__/all.test.ts.snap) for a new ID.
4. Review the evidence and the impact on Daodan's dependency inventory as described in
   [the project rules](../AGENTS.md). Check the workflow results for the change.

### Category guidelines

Choose the [category](./src/types/techs.ts) that best describes how projects use the technology.
Hosting includes compute platforms such as EC2 and GCE. Use SaaS for a hosted service consumed by a project.
Language-specific readers live in `src/rules/spec/`. A library that needs only a package-name match can use
a regular category rule.

### Dependency names

Check the package names and aliases against the appropriate registry.

- [Docker Hub](https://hub.docker.com/), [GitHub Actions](https://github.com/marketplace?type=actions)
  and [Terraform Registry](https://registry.terraform.io/)
- [Go packages](https://pkg.go.dev/), [npm](https://www.npmjs.com/) and [Packagist](https://packagist.org/)
- [PyPI](https://pypi.org/), [RubyGems](https://rubygems.org/) and [crates.io](https://crates.io/)

### Fields that match evidence

- A string `name` in a `dependencies` entry matches the whole package name. For `githubAction`, the `owner/repo` part
  ignores case and any path after it is case-sensitive, as on GitHub. An empty name is rejected when the
  rule is loaded.
- `files` accepts a list of literal names or one regular expression. End a name with `/` to match a directory,
  e.g. `.circleci/`. A file or an extension of the same rule comes before its directory, because Daodan declares a
  technology on a file and only mentions it on a directory. With `matchFullPath`, the name is compared with the path
  relative to the analysed root. A regular expression only ever matches regular files.
- `pythonImports` lists case-sensitive module names and matches their submodules too. For a third-party
  library, use its import name here (`wx` for wxPython) and its distribution name in `dependencies`.
  For a standard-library toolkit such as Tkinter, `pythonImports: ['tkinter']` is sufficient.
  For a shared namespace, use the narrowest name that identifies the toolkit. GTK uses `gi.repository.Gtk`,
  so `from gi.repository import Gtk` identifies GTK and `from gi.repository import GLib` does not.
- `dotenv` matches variable names exactly. End a name with `_` to match every variable in that
  namespace, e.g. `ANTHROPIC_` matches `ANTHROPIC_API_KEY`.
- `hosts` lists exact HTTP(S) hostnames. A match is reported under `mentions` and does not add the technology.
- `deploymentConfig: true` marks the rule's `files` as a deployment configuration. Only such a rule can place a
  module inside a hosting component. Set it on a platform whose file commits the project to deploying
  there, e.g. `vercel.json` or `fly.toml`.

### Naming and matching

Use lowercase IDs. Follow the existing naming of the family, such as `aws.lambda` or `apache_airflow`.
Add a language suffix to disambiguate common words, as in `doctrinephp`. Give a cloud offering its own ID
only when the evidence distinguishes it from the open-source package. The
[rule quality tests](./src/rules/quality.test.ts) check examples, overlapping matches and the small set of
IDs supplied indirectly by another rule or reader.

## Add a manifest or lockfile reader

The exact releases of npm, pnpm 9, Yarn and Bun come from [readers of our own](./src/rules/spec/nodejs/lockfiles.ts), those
of the other lockfiles from [OSV-SCALIBR's](../docs/upstream-gaps.md#updating-the-lockfile-readers-from-osv-scalibr).
Add one of SCALIBR's before writing another reader here. The steps below are for what SCALIBR does not read: requests,
components and services.

1. Check the existing readers in [`src/rules/spec/`](./src/rules/spec) and Daodan's
   [pre-map](../daodan/core/premap). Reuse declarations Daodan already provides through
   [`--declarations`](./README.md#declarations-read-by-other-tools).
2. For a new reader, follow the [Go example](./src/rules/spec/golang/index.ts). Register the matcher in
   the ecosystem's `index.ts` and import it in [`spec/index.ts`](./src/rules/spec/index.ts).
   Use `component.ts` for a component and `lockfile.ts` for a lockfile. Read project files through the
   provider and never execute project code.
3. Record the manifest path, package name and declared constraint with `Payload.declare`.
   Preserve the line and any marker, target, group or alias the reader knows. Keep lockfile selections
   separate. [Daodan's version engine](../daodan/core/versions.py) handles version comparisons.
4. Add fixtures for a valid manifest, an invalid one and any relevant difference between a request and
   a resolved release. Check the [evidence output](./README.md#manifest-declarations-in-the-json-output)
   through the workflow, including declaration sites and the absence of private URLs.
