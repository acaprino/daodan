# Step 8 with complete repositories

## Decision before selection

**Example.** A Compose file declares a public host for the shop. The checkout service
reads the key in another file. A trace from the checkout handler should show the read,
the right service and the host, with both source locations. A caller in another module
can also pass a region to a helper. An input-dependent region leaves the host open.

Select nine new public GitHub repositories with different owners. Take three cases
per mechanism, covering Python and the JavaScript family. Search by API syntax and
configuration names, then review the source manually. Prefer small repositories with
one main language and simple dependency graphs. Keep whole pinned Git checkouts.
Exclude forks, copies, submodules, links, vendored examples, ambiguous expectations,
secret values and repositories named in the previous search results available here
or in Daodan's versioned examples, documentation, tests or benchmarks. This cannot
rule out unrecorded trials or all renames. This is a challenge set, not a random sample.

1. **Deployment.** Require the public key in source, a corresponding explicit
   service environment assignment in Compose and a fixed host for that service.
   Record the read, configuration file, line and unit. Do not select a deployment
   based only on a matching name.
2. **Imported configuration.** Require the original declaration or environment
   read in a separate module. A public key alone supplies no host. A fixed domain
   must match the value and the declaration's location.
3. **Cross-file calls.** Require the exact direct edge from the reviewed caller
   and the address in the trace, with the supplied host, or no fixed answer for
   dynamic input. Include both known and unknown arguments across the group.
   Check that the helper has no unconditional host.

Commit expectations, pins, scorer and product before the first full-project run.
Use GitHub Actions and Kiri only, without AI, application commands or Step 7.
No prepared answers in the graph and no edits to a checkout. Count each repository
once. Require a verified revision, an index and the published Step 8 cache.
An unavailable prerequisite is unmeasured and remains in the denominator.
Count missing candidates, links and proof separately from wrong hosts or provenance.
An absent address or edge cannot earn credit for abstaining. Report partial evidence.
Freeze the cohort and reader during measurement, with no case replacement.
Retry only individual infrastructure failures at the same revision. Report the first
measurement independently of later regression checks. No static result proves traffic.
