# Step 8 · thirty new projects

## Protocol before labelling

**Example.** A shop uses a fixed payment host in one file. Another shop chooses its region
from an incoming request. A third has a helper called from three locations. Each shop gets
one primary result, even if a single helper accounts for several caller pairs.

Freeze Daodan at `206b4056b75f5c539984904980b67fff56cdc8e3`. Use the same single-file
snapshot and official indexers as the [previous sample](README.md#independent-step-8-sample).
This measures address evidence in that context. Full repository coverage, deployment
configuration outside the file, network activity and population accuracy are outside its scope.

- Use 30 public non-fork GitHub repositories with distinct owners. Take ten Python,
  ten TypeScript and ten JavaScript files, 350–20,000 bytes. Pin one unmodified source file
  by commit and Git blob per repository. Record the repository ID as well as its name.
- In each language take two sites in each category below. Use GitHub code search with
  `https` and terms for hosts, region, language, domains and environment reads. Select by
  source inspection alone. This is a purposive challenge set. Include syntax variants
  even where current support is doubtful. Avoid generated or vendored files, tests, copies,
  credentials, multiple addresses on the reviewed line and ambiguous ground truth.
- Exclude repositories already named in Daodan's versioned examples, tests, documentation
  and benchmarks, including earlier samples. Exclude source blobs already in local Git
  history. This does not cover unrecorded experiments or all repository renames.
- Record one primary expression per repository with its line and a short justification.
  For caller-dependent expressions enumerate every direct call in the file, including
  unknown inputs. Require distinct call lines. Only accept URL expressions with a fixed
  `://` and a public reviewable authority. Include variables in the path.
- Publish labels and the scorer in Git before the first measurement. During measurement
  freeze source, labels, scoring and reader. Never replace a project or tune on the results.
  Only infrastructure failures can be retried, individually, on the same revision.

| Category | Required evidence at the reviewed site |
|---|---|
| Literal | Exact written host and mention grade |
| Constant | Exact inferred host and location of its declaration |
| Environment | Public key and read location, no unconditional host |
| Caller | No unconditional host, exact conditional hosts for the specified direct calls, no answer on unknown inputs |
| Open | A real graph row without a fixed host when the input is unknown |

Use the Windows container workflow on GitHub Actions, with the model disabled, no
project commands and no Step 7. Require a verified blob, a fresh index in Kiri and a
readable cached Step 8 assembly. Score only the published graph and its traces.
One readable candidate and one graph row must agree on file, line and column.
If either is absent or ambiguous, count the project as missed even for a negative control.
An unavailable source, index or assembly is unmeasured and remains in the denominator of 30.
Report missing evidence, wrong host or provenance, unexpected attributions and correct
abstentions separately. Absence of a host alone cannot prove understanding of its cause.
Report every case, counts by language and category, and caller pairs separately.
Require all expected evidence and no wrong or extra answers for a complete match.
Keep the safety verdict (no false attribution) separate from the completeness score.

## Frozen inputs and replay

The [labels](blind30.json) list the expression, public proof and source rationale for
each project. The GitHub search used the recorded query, `language` and `size:350..20000`.
Rank is the one-based position in the retrieved page of 100 at selection time. Rankings
can change. `size_kib` is GitHub's repository size at selection, separate from the size of
the single file supplied to Daodan. Repository names were checked against the base tree
and historical changes in benchmarks, examples, tests and docs. Source blob IDs were
checked against `git rev-list --all --objects` before the labels entered the repository.

Use `windows-containers.yml` with `host_context=off`, `stack_case=off` and space-separated
pytest selectors under `tests`. For example, `benchmarks/service-hosts/blind30.py::test_blind30[17]`
selects one file. Include `benchmarks/service-hosts/blind30.py::test_protocol` and
`benchmarks/service-hosts/holdout.py::test_scoring` once for the controls.
Read `INDEX`, `ASSEMBLY` and `BLIND30` lines for every selector. The runner fails on
unsafe attributions. An incomplete result can still pass. No host is logged.
