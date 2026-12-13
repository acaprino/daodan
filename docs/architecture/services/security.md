# Dependency security

## One machine

Run `daodan security serve` in a trusted working directory. It starts a foreground process on
`127.0.0.1:8765`, prints its public key and updates the catalog immediately. Leave it running for automatic
refreshes. Use `daodan security update` for one refresh without a listener. The first download includes the
npm, PyPI and crates.io archives and can take several minutes. Reserve space for the downloads, SQLite,
its write-ahead log and the previous generation. The server holds compressed copies in memory.

Use `daodan security status` to check availability. The catalog lives in the `security` folder of Daodan's
per-user cache. An absolute `DAODAN_SHARED_DIR` moves the shared cache. Use the same location for the local
updater and Daodan, outside any analyzed project. Protect the cache against writes by other users.

After the first refresh, scan a project as usual. The following example writes the snapshot outside the project.

```sh
daodan snapshot write /path/to/project --out /path/to/run/manifest.sqlite
daodan security scan /path/to/run/manifest.sqlite
daodan security scan /path/to/run/manifest.sqlite --watch
```

- Module discovery writes `security.json` beside the manifest, including on a module cache hit. Graph assembly
  checks again when the Python index supplies installed distributions. The report describes that scan.
- The standalone scan, the App's authenticated `GET /api/app/security` for the active run and the MCP tool
  `codebase_map_security(run_id)` recompute against the local catalog. A stale snapshot requires a new analysis.
- `scan --watch` checks the saved evidence every ten seconds and emits one JSON line initially and when the
  findings, support notices, coverage or source availability change. A project edit still requires a new snapshot.
- A single scan exits with 1 for matching advisories, 2 for incomplete coverage or errors without matches
  and 0 for a completed check with no matches. Release notices are separate. A missing catalog does not
  block code analysis. Scanning itself sends no package names, source files or project paths to the updater.

## One publisher and multiple installations

On the publisher, `daodan security serve --port 8765 --interval 300` checks for new editions every five
minutes. The minimum interval is 60 seconds. EPSS and support cycles are checked hourly. Upstream publication
and client polling add delay. Each conditional request uses the upstream ETag when available.

Keep `security/signing.key` private, back it up securely and give clients the printed Ed25519 **public** key
through a trusted channel. The server binds to loopback only. For a remote installation, provide HTTPS and
customer authentication at a reverse proxy or inside a private distribution network. The built-in listener
has no accounts, billing or access controls. Use a separate client cache. On each client run

```sh
daodan security sync --server https://updates.example.org --public-key PUBLIC_KEY_HEX --watch
```

Without `--watch` the client syncs once. On localhost HTTP is accepted too. The client verifies the signature of
`/v1/index.json` against the pinned key, rejects expired manifests and regressions, and checks the SHA-256 digest
and record count of each changed `/v1/<feed>.jsonl.gz`. Each sync commits as a unit. A failed transfer leaves
the previous local catalog available. The publisher replaces each source independently, so a failed source
keeps its previous data with its error and the actual time of its last successful check. Timestamps are Unix
seconds. After 24 hours without a successful check, a feed is stale.

## How to read an alert

A match describes a package name, ecosystem and selected version. Verify the origin for mirrors, forks and
private packages. Review the condition and the referenced code before concluding that a vulnerability is
reachable. A malicious dependency can have effects during installation. A matching version alone cannot
establish whether an incident occurred. Check the original advisory before choosing an upgrade.

| Evidence | Coverage |
| --- | --- |
| `resolved` | Python and Rust packages in Daodan's module resolutions, with directness, source path and platform markers where supplied |
| `installed` | Python distributions reported by the indexer, with their environment root |
| `locked` | npm package-lock v2/v3 packages table. Linked workspaces and entries with a non-public registry URL are skipped. A missing registry URL leaves origin unverified. |
| `releases` | Numeric support cycles for exact package URLs and exact three-part Node and Python toolchain declarations. A newer release need not be a security fix. |

Declarations and ranges alone are insufficient evidence of the selected version. `gaps` lists the limits the
scanner encountered. Coverage also depends on the project readers' gaps. pip uses PEP 440 ordering, npm and
crates.io use SemVer. Explicit OSV versions and affected intervals are combined. `fixed` records the boundary
reported by that source. Matches sharing a primary CVE or GitHub identifier are grouped per coordinate.
`kev` gives the date CISA listed a CVE. `epss` is a daily probability estimate, independent of evidence of
exploitation in this project.

## Sources and reuse

Only GHSA, MAL, PYSEC and RUSTSEC records from the selected [OSV archives](https://google.github.io/osv.dev/data/)
enter the catalog. It also includes [CISA KEV](https://github.com/cisagov/kev-data),
[FIRST EPSS](https://www.first.org/epss/data) and version and support data from [endoflife.date](https://endoflife.date).
Source links and licensing notices travel with the signed manifest. Keep the
[notices](../../../daodan/security/NOTICE.txt) with redistributed data. MIT covers Daodan's code.
Customer deployments must separately respect each data source's terms, including those for EPSS.

## Verification

Run the focused tests on Modal with `modal run tests/modal_pytest.py --args "tests/test_security.py -q"`.
The live source and signed transfer test opts in through `DAODAN_SECURITY_LIVE=1` inside the test container.
It only downloads public data and transfers the resulting feeds to a second cache over loopback.
