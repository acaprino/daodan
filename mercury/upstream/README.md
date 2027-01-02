# Maintaining Mercury's upstream inputs

The [stack-catalog agent](../../.claude/agents/stack-catalog.md) reviews the following sources together.
The review compares upstream changes with shipped behavior. A registry entry is a candidate for a reader.
It carries no claim about installed packages or vulnerability checks.

**Example.** A shop adds `Chart.yaml`. The Helm manager can identify the file while its
package chart is still unread. A future extractor needs a chart with a dependency and a
nearby chart without one before the review credits that feature.

| Source | Pin | What to compare |
|---|---|---|
| Specfy | [Specfy protocol](../../docs/upstream-gaps.md#updating-the-stack-recognizer-from-specfy) | Technology rules, new and renamed IDs, aliases, evidence and attribution |
| Renovate | [sources.json](sources.json), npm distribution, AGPL-3.0-only | Standard and custom manager IDs, categories, automatic detection, changes to default filenames and manager logic |
| OSV-Scalibr | [sources.json](sources.json), GitHub source archive, Apache-2.0 | Filesystem extractors and their tests, lock formats, sources, peer groups, optional and development edges |
| Go module parser | [go.mod](../scalibr/go.mod) and [go.sum](../scalibr/go.sum), `golang.org/x/mod`, BSD-3-Clause | Compare `modfile` with the Go command for `require`, indirect comments, workspace membership and replacements. Check the WebAssembly build and bundled licenses |
| OSV-Scanner | [Offline comparison](../../benchmarks/dependency-check/lockfiles/README.md) | Release digest and the Scalibr revision selected by that release's go.mod. Record any intentional difference from the pin |
| Parser publishers | [package.json](../package.json) and [lock](../package-lock.json) | All direct dependencies, resolved transitive changes, licenses, Node requirements and grammar versions. Include pnpm dependency-path, `@pnpm/parse-overrides`, `npm-package-arg`, Yarn parsers, jsonc-parser, YAML and Actions expressions. Compare selector and `$` reference handling with npm Arborist's `OverrideSet` and `Edge` |
| Simple Icons, CNCF Landscape, Rune Brands and additions | [Service registry](../../docs/reference/service-registry.md#refreshing-the-registry) | Names, marks, terms, links, collisions and associations with existing IDs |

## Review an update

**Example.** An upstream change adds a pnpm lock variant. The review identifies the changed
reader, compares a new fixture with its manager and checks the old fixtures again. The old
reader stays available until the candidate accounts for both formats or reports the limit.

1. Compare each pin with its official release and source history. Obtain both archives from
   the URLs in the pins, verify the release identity and digest against the reviewed source.
   Keep the archives outside the repository. Neither archive is executed, installed or shipped.
2. Run the following from the repository root with Daodan's core requirements and JavaScript grammar.
   The default is read-only. A digest mismatch stops before parsing. Review a new pin in a working
   copy before comparing the candidate. Exit 0 means the baseline matches. A difference exits 1
   and names each affected manager or directory. `changed defaults` calls for a selector review,
   `changed implementation` for reader behavior and test cases. Keep the report for the review.

   ```sh
   python mercury/upstream/refresh.py /path/to/renovate.tgz /path/to/osv-scalibr.tar.gz
   ```

3. Inspect changes to [manager metadata](../src/managers.json) and the [per-directory fingerprints](readers.json).
   Derive file selectors in [managerFiles.ts](../src/managerFiles.ts) from the format's published
   contract. Keep configuration-only managers disabled. Review code and tests separately, including changes
   outside the indexed directories. Reproduce the behavior with the publisher's parser and Daodan's own
   algorithms. Do not copy upstream program text, regex tables, templates, presets or update routines.
4. After review, repeat with `--write` to update the two generated JSON files. Repeat without that option.
   A changed list of automatic managers requires a decision for each selector. Check negative cases,
   excluded paths, malformed input, secret handling, stable IDs and the [security coverage](../../docs/plans/copertura-dipendenze.md).
5. Follow the [packaged CLI procedure](../CONTRIBUTING.md) and record reviewed revisions, accepted changes,
   outstanding differences, affected fixtures and the rollback set in the [support register](../../docs/upstream-gaps.md#version-support).
   Update the source pins, fingerprints, runtime and tests together. Never start a project on the host.
6. For changes to Actions, GitLab, SourceHut or Yarn, check the [workflow reader](../../daodan/core/premap/mercury_ci.py),
   [pipeline paths](../../daodan/core/premap/mercury_ci_files.py), [Yarn reader](../../daodan/core/premap/mercury_yarn.py)
   and [bundled commands](../../daodan/core/premap/mercury_readers.py). Compare their output on the synthetic
   [parser and failure cases](../../tests/test_mercury_readers.py). Keep cache revisions in sync with changes to facts.
   Report an offline comparison and a Kiri run separately.

Only the manager identifiers, their categories and whether they have default file patterns come from
the Renovate distribution. The other fields in the baseline are digests used during maintenance.
The development tooling is excluded from the Mercury package.
