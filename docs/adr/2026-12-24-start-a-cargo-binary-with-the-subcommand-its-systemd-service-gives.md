# Start a Cargo binary with the subcommand the project's own systemd service gives it

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

`cargo metadata` names each binary of a package and none of its arguments. A program that asks for a subcommand prints
its usage and ends, so a start without the word always fails.

The project can say the missing word in another file, one that starts the program. The
[reference corpus](../reference/reference-corpus.md) gives the measure. Of its 238 projects, 40 have a `Cargo.toml`.
Two of them have a web server that asks for a subcommand. In both a systemd service of the project gives it, and it is
the word their reference start through Cargo has. Two MCP servers and two daemons of the corpus also start with a
subcommand, which no service gives. The other Cargo binaries that run with one are command-line tools.

Finding fewer commands without a model is normal, and Daodan adds no heuristic to even out the counts
([tools and AI together](../product-brief.md#strumenti-e-ia-lavorano-insieme)). Here the owner asked for the general
pattern, a Cargo binary that needs a subcommand (24 December 2026), and the word is read from the file that states it.

## Decision

A server that asks for a subcommand gets the one its systemd service runs it with
([example](../reference/build-tools/cargo.md#commands-daodan-runs)).

- `premap.cargo._service_words` reads `ExecStart` in each `.service` file of the project. The first word after the
  program is the subcommand of the binary with that file name. An option, a path, a number, a variable, a specifier
  or what the secret scan takes for a credential is none.
- The words after it stay out. They belong to the installed system, and one can be a secret.
- The start with the word is one more start of that binary, declared by the service, and it runs first
  (`dynamic._start_priority`). Cargo's own start stays beside it. A person who had chosen that one keeps it.
- A binary that Daodan sees open a window (`premap.cargo._display`) gets no start with the word: its window opens
  without it.
- Only a service that can be enabled (`[Install]`) and keeps running counts. One with `Type=oneshot`, or that only a
  timer or another unit starts, is a job.
- Every such service that starts the program must give the same word. Where two differ, one gives none or one cannot
  be read, nothing is added: Daodan does not choose which of two programs a person wants.
- The program is always a binary Cargo declares. A service alone makes no start, like
  [any launch file](2026-12-18-take-programmatic-commands-from-four-sources.md).
- Nothing else of the service is taken. Its `Environment` can hold a secret, and its user and folders are those of an
  installed system. What the program then asks for is the person's to give, as for any start.
- The snapshot records `.service` files, as it does the other configuration files
  ([ADR](2026-12-30-collect-files-from-one-register-its-consumers-declare.md)).

Decision rule, written before the measure. The five projects of the
[W3 pilot](../../benchmarks/minimum-product/pilot.md) run without a model. The reader stays if the server that printed
its usage gets past it, and if no project loses a start that was ready or a suite that passed. Otherwise it goes.

In the [run](../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026) the server got past its usage and
stopped on a secret nobody had given. No ready start was lost. One suite that had passed left the plan, and by its
letter the rule would drop the reader for it. An earlier change removed that suite, in a project where the reader adds
no start. The reader stays.

## Alternatives considered

- Leave the word to the model: Daodan runs without one by default. In the pilots with a model the word was found in
  [one run](../../benchmarks/module-runtime/README.md) and missed in
  [another](../../benchmarks/minimum-product/pilot.md).
- One start for each binary, with the word where there is one: a program that opens its window without the word would
  run only its daemon, and a start chosen before would change its command.
- Ask the program itself, with `--help`: it would run the project's code to plan a run, and each argument parser
  prints its subcommands in its own way. No output says which one is the server.
- The CI steps that leave a program running (`target/debug/shopd serve &`): one project of the corpus. Its steps also
  run commands of the same program that start nothing.
- The `ENTRYPOINT` and `CMD` of a Dockerfile: in the two projects they do not name the word beside the binary. The
  image is already a start of its own, with its own command. Where that command lacks the word, as in one of the two,
  the image ends with its usage.
- The arguments of a Kubernetes container: where the corpus has them, they follow the image's entry point, whose
  program the manifest does not name.
- The documentation: it goes only to the model.
- The same for Go: no `.service` file of a Go project of the corpus gives its own program a subcommand.
- systemd's own reader: `systemd-analyze verify` writes the command it parsed only among its debug lines, whose form
  no page fixes, and it reads the unit with those of the machine it runs on. `configparser` of the standard library
  reads the unit, and `argv` of `daodan/core/premap/shell.py` the two words.

## Consequences

- A server that needs the word its service gives gets past its usage. What it asks for next, such as a secret, is the
  person's: the App [asks for a variable](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md) the program names.
- A binary that needs a subcommand no service names still ends with its usage. The model can propose the word.
- A value in the place of the subcommand (`shopd eth0`) reads as one: nothing in the file tells them apart.
- A service that starts the program through another one (`env`, `sh -c`) is not seen, whatever its word.
- A service is matched by the program's name alone. A binary installed under another name gets no word, and two
  packages with a binary of the same name get the same one.
- A window Daodan does not see ([the limits](2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md#consequences))
  has the service's start first, and the person can choose the other.
- A program that needs two words (`server start`) gets the first. No `.service` file of the corpus has two.

## Evidence

- [`tests/test_codebase_map_premap.py`](../../tests/test_codebase_map_premap.py)
  (`test_a_binary_also_starts_with_the_subcommand_the_projects_own_systemd_service_gives_it`)
- [The pilot of 24 December 2026](../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026) and its replay
  (`test_a_server_gets_past_its_usage_with_the_word_of_its_service`): the same server without the word and with it
- [`benchmarks/start-recipe/README.md`](../../benchmarks/start-recipe/README.md): starts that end for their arguments

## Related

- [Take programmatic commands from four sources, and give launch files to the model as command nodes](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Build a start recipe before every start, and record its prediction beside the outcome](2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)
