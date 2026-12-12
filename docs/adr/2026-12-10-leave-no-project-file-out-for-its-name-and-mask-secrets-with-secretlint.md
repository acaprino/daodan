# Leave no project file out for its name; mask secrets with Secretlint where a text leaves

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

Daodan kept files whose name suggested a secret away from the analysis. The container copy withheld `credentials.*`,
`secrets.*`, `*.pem`, `*.key`, `.npmrc` and untracked `.env` files, and `daodan.secrets` classified files by
secret-like names, an entropy check and a content scanner of its own, so the walk, the snapshot, the stack tool's
perimeter, the source reader, the boxes and the review guard skipped them. In the Kiri corpus 25 of 84 projects had
such files, and their build, tests or restore broke on them: `secrets.rs` in atuin, test keys in dex, an `.npmrc` with
`legacy-peer-deps=true` in spring-boot-admin, so `npm ci` failed. A name is no evidence of a secret: a module called
`secrets.rs` is code.

## Decision

The owner's rule: what is in the project is in the project.

1. **No file is left out, or treated apart, for its name or content.** The walk (`source_files.iter_walked`), the
   snapshot (`source_files.is_inventory_path` decides by kind, never by a secret-sounding name; an environment file is
   recorded by its name, with no language), the stack tool's perimeter, the source reader, the boxes, the review guard
   and the container copy (`container.carried`, `copy_perimeter`) treat `secrets.rs`, `credentials.json`, `*.pem`,
   `.npmrc`, `*.tfvars` and `.env` like any other file. What stays out of the copy is what Git ignores or the
   perimeter does not walk, never a file for its name.
2. **Secretlint is the one detector, and it fails closed.** Secretlint, pinned by version and SHA-256
   (`secret_mask.VERSION`, recommended preset in `daodan/data/secretlintrc.json`), masks a secret where a text leaves
   Daodan for a model, an MCP client or a persisted context artifact (`secret_mask.masked`, `tool_result`). When it
   cannot run, times out or answers what cannot be read, the result is a `Gap` and nothing is sent or written. The
   review guard forbids the files Secretlint flags, none for its name (`review_guard`).
3. **An environment file's name never keeps it from the host; it decides what the container does with its values.**
   `daodan.secrets` (`is_env_file`, `is_env_example`) says by name alone which files are environment files and which
   are published examples. Before project code starts, a reader container of Daodan with `--network none` parses the
   tracked `.env` files, and their non-example values in the copy become placeholders (`container.dotenv_values`,
   `_named_copy`, `named`); kept outputs mask the known values (`container.masker`). The files' real values reach only
   Daodan's helper `daodan-dockerfile`, which runs BuildKit's parser and Compose's `config` and no project code
   (`container_runner.TOOLS["daodan-dockerfile"]["values"]`, `container.run_commands(values=True)`). A variable a run
   names from a tracked `.env` file (`dotenv_env`: the person's choice, a Dockerfile build argument) reaches its
   phases with its value, never on record and masked in what the run keeps.
4. **Secretlint is also to run before a text enters the graph** (the owner's requirement), once its cost on a whole
   repository is measured. Not built yet.

## Alternatives considered

- Exclude files by a secret-like name, the previous behaviour: it broke the build or tests of 25 of 84 corpus
  projects, and a name says nothing reliable about content.
- An entropy check and Daodan's own content scanner: removed; a hand-written detector where a maintained tool,
  Secretlint, does the job.

## Consequences

- A secret in any file is read, hashed and indexed in full (`manifest.sqlite`, `retrieval.sqlite`) and is guarded
  only where a text leaves, until point 4 is built.
- What the preset does not recognise, such as a password the project chose (`POSTGRES_PASSWORD=changethis`), passes
  unmasked; it is a listed secret hole.
- Placeholders keep empty values, booleans and numbers of up to five digits (`container.UNMASKED`), so Compose still
  reads ports and flags; example files (`example`, `sample`, `template`, `dist`) are public.
- An output that still holds a secret's bytes is discarded (`output_withheld`), never patched.

## Evidence

- [Secrets and masking](../architecture/services/secrets-and-masking.md), including «Known secret holes»
- [`daodan/secrets/README.md`](../../daodan/secrets/README.md)
- Kiri corpus run `48558041954`: the 25 of 84 projects whose build broke on a withheld file
- [`tests/test_secrets_module.py`](../../tests/test_secrets_module.py),
  [`tests/test_codebase_map_secret_files.py`](../../tests/test_codebase_map_secret_files.py),
  [`tests/test_codebase_map_secret_mask.py`](../../tests/test_codebase_map_secret_mask.py),
  [`tests/test_senior_review_guard.py`](../../tests/test_senior_review_guard.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Name environment files with one rule, by name alone, and open a true one only in the container](2026-12-06-name-environment-files-with-one-rule-and-open-a-true-one-only-in-the-container.md) (partially superseded by this decision)
