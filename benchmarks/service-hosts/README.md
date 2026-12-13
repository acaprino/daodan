# Service host evidence

Run only on Modal with the named test file `benchmarks/service-hosts/measure.py -s`.
Use the commit in each example's source.json for Atuin, Healthchecks and Caprine.
Extract regular source/config files up to 2 MB, never run them. Compare those projects
and the synthetic sites at the same revisions before and after the fork change.
Only file, line, registered technology and hostname count as a site. Report counts and
digests, never publication of project values. A difference on a real project requires
inspection before treating it as a gain. The synthetic expected sites are the oracle.

Keep a single host detector if it preserves the eleven original grammars, valid JSON and
YAML sites, handles the fork's four additional grammars and environment templates, has no
false positives on negative controls, and the same rule works on multiple real projects.
Compare median of three fresh stack runs excluding inventory creation and downloads,
peak RSS for Node and the Python worker separately, candidate files and gaps. No
hardware-independent speed claim or pass/fail based on elapsed time.

## Reproduction and decision

- Run the manual `modal.yml` workflow on a revision with `run=tests` and
  `tests=benchmarks/service-hosts/measure.py -s`. For the old pin see
  [b972a8222](https://github.com/acaprino/daodan/actions/runs/49124754904).
  Fetch just the regular files in the sample. No install or command from those projects runs.
- The example revisions are Atuin `fd95859e`, Healthchecks `6c05a7ad`, Caprine `c3cbcf94`.
  The digest covers sorted tuples of technology, hostname, relative path and one-based line.
  Three fresh workers per Node version must return identical tuples. An independent API read of the same files
  checks the projection. These repetitions measure the scanner and are absent from production.
- Cold means a new process with the pinned tools already installed. Record median elapsed ms
  for staging, scanner and normalization, and maximum process RSS in KiB via Linux `getrusage`.
  Python's high water can include memory inherited from the fixture process. Never sum the peaks.
  Count inventory files, not all files in the upstream repository.

## What changed

The .12 fork already indexed rule hosts in `loader.ts`, exported them via `catalogue.ts` and collected
`HostMention` in the recursive payload. But `findings` in `cli.ts` selected only evidence, declarations
and children. Calling the full CLI to recover mentions would have serialized private dependency URLs.
Daodan therefore had two host passes over eligible files, including its own 119-line recognizer.
On failure of Node it could even report new Python-only results from a different read.

In [.14](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.14)
one fork invocation and one host pass operate on the hash-verified inventory. A valid cache hit costs
zero invocations. Staging and independent readers of imports and manifests still read files.
The registry contains 40 distinct hosts for 35 ids, all supplied by the fork. Daodan verifies each
association and file before keeping the site as `host`, `mentioned`, `stack-analyser@1.27.6-daodan.14`.
It never infers installation, configuration, use or execution from it, even with a declaration elsewhere.
The same input does not create another history observation on a cache hit.

| Concern | Daodan before | Fork .12 | Fork .14 |
|---|---|---|---|
| Source | 11 Tree-sitter grammars | Regex over comments and strings | 15 bundled [Web Tree-sitter](https://github.com/tree-sitter/tree-sitter/blob/master/lib/binding_web/README.md) grammars |
| Config | PyYAML also accepted non-JSON | YAML with positions, dotenv token matching | JSON.parse validation, YAML document positions and [dotenv.parse](https://www.npmjs.com/package/dotenv) on templates |
| URL | urlsplit, checked port | authority regex, no userinfo | [WHATWG URL](https://nodejs.org/api/url.html#urlhostname), HTTP(S), exact canonical hostname, one terminal dot permitted |
| Deduplication | id, host, file, line | first host per file | id, host, file, line across nested components |
| Perimeter | inventory except known locks and registry metadata | extra directory and test exclusions | explicit inventory wins, standard exclusions for standalone defaults, no live dotenv, no known locks |
| Error | separate host checker, some read failures became empty | 500,000-byte limit and silent omissions | eight concurrent reads of at most 2,000,000 bytes, per-file reason, no parser excerpts |

### Custom code that remains

- Against `620d71688`, the five Daodan runtime modules for the scanner, recognition, registry,
  host detection and attribution changed by +154/−270 lines including deletion of `registry_hosts.py`.
  The fork's two host modules total 298 lines including grammar maps and comments (previously 167).
  Tree-sitter supplies the syntax, not the set of string node names, Vue script language, Dart delimiters,
  or the boundary beyond which interpolation cannot change an authority. The adapter uses AST positions,
  skips comments and never expands project values. Only a fixed prefix through `/`, `?` or `#` permits
  a dynamic tail. No pattern scans source text for strings.
- JSON.parse has no source positions. YAML provides scalar locations after JSON validation. dotenv
  returns a dictionary without locations, so an assignment must parse identically on its line and in
  the document. Multiline or overridden values in dotenv, composed strings, escaped source schemes
  and generated hostnames are outside this literal-only guarantee. Lines identify scalar starts.
- The URL adapter restricts permissive WHATWG normalization and uses the catalogue to select a service.
  The CLI projection drops legacy tuples and URL-bearing identifiers. These are structural checks.
  Secretlint remains the only secret detector. The full legacy CLI is unsuitable for evidence storage.
- Daodan keeps the inventory boundary, typed projection, deduplication, history, gaps and confidence
  policy. It supplies no URL or literal parser. These checks require the local registry, inventory or
  scan identity. A SHA-256 receipt in the user cache lets Daodan reuse only the exact published bytes of
  each working record, including attribution. Its key covers the path and the scanner's release hash.
  A failed scanner contributes no new signs. Only a prior site for unchanged inputs
  can survive, marked by its original scan and a gap. A completed scan replaces the previous signs.

## Results on 13 December 2026

[Original fork tests](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49106767499)
passed 3,293 tests. [The .13 suite](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49126098762)
passed 3,323. A [new regression test](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49128535794)
reproduced a YAML tag warning that included a source excerpt on stderr. The manifest readers now suppress
those diagnostics and preserve parser errors as failures. [The .14 release](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49128893475)
passed 3,324 tests, the socket trap, execution canary, isolated missing grammar and packed CLI checks.
The downloaded archive is 6,815,990 bytes at commit `fb86dc0ceb043ea111275423e53f425e2b3a4712`.
Its SHA-256 `3b1bca0ab9bc5bae56c2ecd73194114329e7226d269356264a1d865380d146f6`
matched the workflow and release asset. Verified the package version and 15 WASM grammars before pinning it.

### Coverage

The [.12 baseline](https://github.com/acaprino/daodan/actions/runs/49124754904) had 21 expected sites
in its inventory and omitted two files. The [first .13 run](https://github.com/acaprino/daodan/actions/runs/49126438784)
recovered 21/21, including the negative control for invalid JSON. Moving Ruby and Dart into `stack_sources`
then brought both missing files into scope, with no change to symbol extraction. The integration test also covers `.pyw`, `.jsx`, `.mjs`, `.cjs`, `.mts`, `.cts`, `.exs` and `.kts`
for 23 source extensions in total. Template suffixes are `.example`, `.sample` and `.template`. The [expanded run](https://github.com/acaprino/daodan/actions/runs/49127490031)
found all 23 sites with no extra site. The .12 CLI itself emitted zero mentions in every row.

| Fixture sites | Expected | Old Python | .12 raw API | .14 API and Daodan |
|---|---:|---:|---:|---:|
| Python, JavaScript, TypeScript, TSX, C#, Elixir, Go, Java, Kotlin, PHP, Rust, one each | 11 | 11 | 11 | 11 |
| Swift | 1 | 0 | 1 | 1 |
| Vue script and attribute | 2 | 0 | 1 | 2 |
| Ruby, Dart | 2 | outside inventory | outside inventory | 2 |
| JSON with userinfo, mixed case and terminal dot | 1 | 1 | 0 | 1 |
| YAML multi-document and YML | 3 | 3 | 2 | 3 |
| .env.example | 1 | 0 | 1 | 1 |
| Two Python lines under the caller's test perimeter | 2 | 2 | 0 | 2 |
| Invalid JSON, comments, dynamic authority, lockfile | 0 | 1 | 0 | 0 |

Python had 17 true sites, 1 false positive and 4 missed sites on its own perimeter.
The .12 API had 16 true sites and missed 5 there. The two additional omissions were inventory limits.
The 40 catalogue hosts are also exercised with userinfo, a port, path, query and fragment, alongside 40
lookalikes. Tests also cover omitted and malformed fields, partial YAML, unavailable tools and grammar,
duplicate component evidence, a changed source, retry, receipt verification, history and graph edges.

### Real projects

| Project | Inventory | Old Python | .12 raw API | .14 API and Daodan | Delta against Python |
|---|---:|---:|---:|---:|---|
| Atuin | 716 | 9 | 4 | 9 | Identical digest |
| Healthchecks | 707 | 19 | 15 | 19 | Identical digest |
| Caprine | 28 | 0 | 0 | 0 | Identical digest |

The old API lost five Atuin sites on repeated lines and four Healthchecks sites including a test file.
All 28 old Python sites have identical service, host, file and line in the new output. This is a differential
comparison, with no independent ground truth for undiscovered real URLs. All three projects had an existing
`evidence_outside_snapshot` gap on ordinary evidence, with no host gap. The fixture has one expected
`invalid` gap. `measure.py` now requires both identical production/API sites and the recorded real-project digests.
