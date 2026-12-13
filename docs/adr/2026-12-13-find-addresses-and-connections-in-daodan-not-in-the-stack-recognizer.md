# Find addresses and connections in Daodan, not in the stack recognizer

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

The stack recognizer (the owner's fork of Specfy's stack-analyser) exists to name what a project's files declare:
dependencies, libraries, frameworks, tools. [The decision that put it first](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)
said so: «what the code uses without declaring it (an HTTP call to a service with no SDK) is left to the flow analysis».

On 13 December the fork also became the reader of hostnames in sources. Releases .13 to .15 added a host detector to it
(`src/rules/spec/hosts/`, 15 bundled Tree-sitter grammars), then a reader of simple interpolations that offers a
catalogue host when a variable name or a DNS suffix matches a rule. Daodan takes those rows (`hostHints`, `hostGaps`,
`mentions` in `stack_recognition._signs`) and the optional model task sees nothing else: `delegated_tasks/hosts.py`
sends `basis`, `tech`, `host`, `path` and `line` for each row and can only choose a context for it.

The owner named four mistakes in this: service recognition is coupled to dependency recognition; the fork carries
logic of Daodan's; the model is limited upstream; a later phase's work is done early. The measures agree.

- A service needs no dependency: `const HOST = "api.github.com"; fetch(`https://${HOST}/repos`)` uses GitHub with no
  GitHub package.
- On the 20-project challenge set, literal mentions find 0 of 10 true dynamic sites. Hints find 8 of 10 with 4 wrong
  hosts. Two projects that bind a variable to the GitHub API hostname are missed because the fork has no rule for that
  identifier, and «a model restricted to returned sites cannot recover them».
- A host outside the catalogue is never reported, by construction.
- The detector costs the recognizer its memory: up to 3.26 GiB of Node resident memory on the mixed-grammar fixture.
- Daodan already starts the project's environment, starts the app and passes every outbound connection through its
  own proxy (`daodan/core/egress_proxy.py`). The proxy logs refused, asked and lost connections and the full ceiling
  (`MARK_REFUSED`, `MARK_ASKED`, `MARK_GONE`, `MARK_FULL`). An allowed connection leaves no record. The browser counts
  requests to another origin and keeps no host.

## Decision

One owner in Daodan holds the fact «this project talks to this address», with three kinds of evidence and one
correlation. The stack recognizer returns to declarations.

| Phase | Owner | What it gives |
|---|---|---|
| Stack recognition | stack-analyser | Dependencies and technologies the files declare. No hostname, no interpolation |
| Static addresses | Daodan, from the syntax tree | Every site where a string holds an HTTP(S) authority, whole or with interpolated parts, with the bindings of the names it uses when they are literals in reach |
| Model review | optional delegated task | The reading of a site in its context: which host an expression most likely names, and whether the site is application, test or example |
| Observed connections | `run_and_observe` | The host and port of each connection the proxy allowed, and of each one it refused or asked |
| Correlation | Daodan | The service of an address, from the registry's hosts. An address no registry entry names stays an address |

- The phases are built in this order: observed connections first (the proxy already sees them and the evidence does
  not depend on how the code is written), then static addresses, then the wider model review.
- Evidence keeps its grade. A literal is `mentioned`, a model's reading of a dynamic site is `inferred`, a connection
  the proxy saw is observed. Only an observed connection says the project contacted the address, and only for the
  paths the run reached.
- The static reader has no rule per service, per library or per way of writing a call. It selects string nodes by
  grammar (`daodan/core/languages/_treesitter.py`) and validates an authority with the WHATWG or standard-library URL
  parser. The catalogue is applied after it, never as its filter.
- The reader starts from the value, never from a list of functions that make requests. No table can name every way
  to make a call, and `daodan/data/http-clients.json` holds two clients under its three-project rule. A site is the
  expression whose value holds an authority, rebuilt from the bindings in reach, and its owner is the function that
  contains it. Which library sends it is not needed to say that this function names this address.
- The same reconstruction serves the graph and the flows. `flows.link_facts` stops where this reader does: «a URL or
  method that is not a literal is a gap». A rebuilt value closes that gap for a route inside the project and for an
  address outside it, and the value's authority says which.
- At run time the site comes from the runtime, one hook per language runtime and none per library: the stack of
  project frames when a connection opens. Whether each runtime Daodan starts gives this officially is to be measured
  before it is built.
- A site in code and an observed connection to the same host are joined. The connection says the address is
  contacted, the site says where from, and only the site gives the graph an edge from a function to a service.
- A failed or absent phase is a gap with its cause. It is never proof that the project contacts nothing.
- The fork loses `src/rules/spec/hosts/`, the host fields of its CLI and the grammars bundled for them. `stack_recognition`
  stops reading `hostHints`, `hostGaps` and host `mentions`.

## Alternatives considered

- Add rules to the fork for each missed identifier: rejected. It is a rule on the form of a case, and the next
  project is missed the same way.
- Give the model the whole source and no static reader: rejected. Cost grows with the project, and a site needs a
  file and a line Daodan can verify.
- Dynamic observation alone: rejected. A service on a path the exploration does not reach stays unseen, and the fast
  scan runs nothing.
- Keep the detector in the fork and widen the model task: rejected. The coupling and the memory cost remain.

## Consequences

- The registry's hosts (40 hosts for 35 ids, today «all supplied by the fork») need an owner that is not the
  detector: the catalogue build keeps them, or the registry holds them directly.
- The row of [`docs/upstream-gaps.md`](../upstream-gaps.md) on the CLI's sited host projection is removed with the
  fork change it describes.
- [The service-hosts benchmark](../../benchmarks/service-hosts/README.md) and its challenge set stay as the measure:
  the new reader must keep the 23 fixture sites and the real-project digests, and is scored on the same 20 labelled
  sites, cases 14 and 15 included.
- To settle before acceptance:
  - which step owns the static reader, under [one owner per fact](2026-12-13-run-the-analysis-as-nine-steps-with-one-owner-per-fact.md):
    a sub-step of an existing step or a new one, and whether the fast scan runs it;
  - how far a binding is followed (same file, same module, across imports, through a wrapper `http_wrappers.report`
    proves) and what the analyzer's index gives of a value. Not verified when this was written;
  - which runtimes give the stack at a connection through an official hook, and what it costs the run;
  - what the model may see. Today no URL and no project value reaches it. A reading in context needs the lines around
    a site, masked by Secretlint. This moves a privacy boundary and is the owner's choice;
  - whether an allowed connection is logged by the proxy for every container run or only for the app's run, and how
    a build's registry traffic is told from the app's.

## Evidence

- [List HTTP client functions in a data table keyed by the analyzer's symbol](2026-11-27-list-http-client-functions-in-a-data-table.md):
  the call sites the graph already has and the gap on a URL that is not a literal.

- [benchmarks/service-hosts/README.md](../../benchmarks/service-hosts/README.md): what the fork's detector added,
  its memory and the code that remains.
- [benchmarks/service-hosts/corpus.md](../../benchmarks/service-hosts/corpus.md): the 20-project challenge set, the
  two missed GitHub sites and the model's review.
- The owner's statement of 2026-12-13 in the project thread.
