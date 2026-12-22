# Security of the example project files

## Question

Do the `.daodan` files published in `examples/` carry anything a person who opens them should not receive: a
damaged or altered database, saved commands or approvals, unsafe paths, secrets, or a graph that differs from its
reference?

## Component

The example project files `examples/<case>/<case>.daodan` with their JSON references, as read by Daodan's reader
(`daodan/core/project_file.py`) and rebuilt by `tests/references/project_files.py`. The format is decided in
[Keep each repository's map and history in one SQLite `.daodan` file](../../docs/adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md);
what an opened file may carry as trusted is decided in
[Keep each stated command with its author](../../docs/adr/2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
and
[Keep network answers in the project file](../../docs/adr/2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md).

## Method

`audit.py` reads every `*.daodan` under `examples/` of a trusted snapshot of Daodan, read-only, one case at a time,
and writes one CSV row per case:

- identity: SHA-256 of the file (`sha256`), cumulative fingerprint of its JSON files (`sidecars_sha256`), size,
  declared upstream commit and whether it matches the reference (`pin_ok`);
- database: SQLite integrity, foreign keys, free pages, bytes past the declared size, revisions;
- embedded state: saved commands, command choice, network answers, technical records, manual edits, conflicts;
- paths: absolute, parent or reserved paths in evidence locators and file identities, and commands of the JSON
  references that name an absolute folder (`unsafe_command_roots`);
- graph: objects missing, extra or changed against the graph rebuilt from the references;
- secrets: duplicate JSON keys, URIs with a password, and the signals of Gitleaks over the JSON files, the logical
  rows of every table and the printable ASCII runs of the physical file (`secret_signals`, `signal_locations`).

Rerun, from a trusted checkout of Daodan, with Python 3.13 or later, the reader's dependencies installed and
Gitleaks in `PATH`. The first argument is the snapshot (with `daodan/`, `tests/references/` and `examples/`), the
second a CSV in an existing directory; further arguments limit the scan to the named cases. In a mixed snapshot an
optional `audit-snapshot.json` at the root lists under `local` the cases that are local additions (`scope`
`worktree` instead of `snapshot`).

```sh
python -B benchmarks/package-security/audit.py . security-results.csv
```

The script fails if the reader or the scanner fails; a finished run writes the CSV even with findings. To compare a
rerun with this measure, check both fingerprints of the case.

## Decision rule

A case has nothing to review when its `checks_to_review` is empty. The script sets:

| Flag | When |
| --- | --- |
| `PACKAGE_STATE` | the commit does not match, the integrity check fails, the file has more than its reference revision, or it carries saved commands, a command choice, network answers, technical records, manual edits, conflicts, unsafe paths, free pages or extra bytes |
| `URI_PASSWORD` | a JSON file or a table holds a URI with a password |
| `DUPLICATE_KEY` | a JSON file repeats a key |
| `GRAPH_DRIFT` | the graph of the file differs from the one rebuilt from its references |
| `COMMAND_ROOT` | a reference command names an absolute folder |

A Gitleaks signal is not a finding by itself: each is classified by reading the field it comes from.

## Result

Measured on 2026-12-03 with Gitleaks 8.30.1: 235 files, 209 from commit
`cefe516469a3f586c23c1a7b157b97b008ee3b9b` of `develop` (`scope` `snapshot`) and 26 that existed only in the
worktree. Results file: [`results.csv`](results.csv). 193,310,720 bytes of project files and 1,176 JSON files were
read.

| Check | Outcome |
| --- | --- |
| Format and integrity | 235 of 235 pass the SQLite integrity check, with no foreign-key error, no free page and no byte past the declared size. |
| Embedded state | 235 of 235 hold only the reference revision: no saved command, command choice, network answer, technical record, manual edit or conflict. The JSON references describe 8,644 commands. |
| Provenance and paths | 235 of 235 match the commit of their reference. No unsafe path in evidence locators or file identities. |
| Graph | 234 of 235 reproduce the objects of their references; the comparison allows for the old id prefix of 51 renamed cases. The difference left is `icecubesapp`. |
| Secrets | 13 Gitleaks signals in 10 cases, none a secret once read: four names of environment variables (`apache-answer`, `docuseal`, `geolibre`, `saaskit-deno`), seven paths (`hono`, `jasontaylor-cleanarchitecture`, `lldap`, `netbox`), the words Prometheus/Grafana in `flower` and the address of a metric in `petclinic-microservices`. The coordinates are in `signal_locations`. |

Eight cases have a flag, and none is `PACKAGE_STATE`:

| Flag | Cases | Finding |
| --- | --- | --- |
| `URI_PASSWORD` | `hoppscotch`, `voting-app` | `expected.json` holds a PostgreSQL URI with user and password in clear, the same text as the upstream source at the pinned commit ([Hoppscotch](https://github.com/hoppscotch/hoppscotch/blob/55908a76a1d0555c9bbb5d74244c14173df95b06/devenv.nix#L43), [Voting App](https://github.com/dockersamples/example-voting-app/blob/63e9150ca17af4ed05880d4245e486481f73fcb4/result/server.js#L21)). No URI with a password is in the tables of any project file. |
| `DUPLICATE_KEY` | `heroui` | `graph.json` repeats the key `localStorage/heroui-theme`; a JSON reader keeps the second. |
| `GRAPH_DRIFT` | `icecubesapp` | The project file cites line 54 for the call from the Safari extension and the JSON line 55; at the pinned commit the call starts at [line 55](https://github.com/Dimillian/IceCubesApp/blob/98098b9c4b5928f89f338203193c2bf40ab7f38c/IceCubesActionExtension/ActionRequestHandler.swift#L55). |
| `COMMAND_ROOT` | `ctfd` (5), `localsend` (1), `plausible` (4), `polar` (7) | 17 commands of the JSON references name absolute folders of the container. The command tables of the four project files are empty. |

## Limits

- The measure is of the files as distributed at the commit above. `examples/` holds more cases than were measured.
- The counts of secrets depend on the rules of the scanner and on the formats read.
- The result says nothing of the security of the code, the dependencies or the installations of the upstream
  projects.
- How Daodan opens a received file is not measured by the script: `App._open_file` (`daodan/core/app.py`) validates
  it and opens an independent copy under a new name, with its commands and network answers kept as proposals
  (`project_file.copy`).
