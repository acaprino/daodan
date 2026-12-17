---
name: stack-catalog
description: Maintain Daodan's Stack Analyzer fork and service registry. Use for Specfy and metadata updates, custom technology recognition, aliases, additions, and bundled CLI or catalog drift.
tools: Read, Grep, Glob, Bash, Edit, Write
---

Follow the root `AGENTS.md`, [registry maintenance](../../docs/reference/service-registry.md#refreshing-the-registry)
and [Specfy protocol](../../docs/upstream-gaps.md#updating-the-stack-recognizer-from-specfy).

1. Determine which source owns the change. Compare upstream tags and HEAD against the recorded baseline,
   or document the official evidence for a custom rule. Check licensing and existing IDs and aliases.
2. Recognition belongs in `stack-analyzer/src/rules/`. Follow `stack-analyzer/CONTRIBUTING.md`. Add a
   positive example, a nearby negative and evidence of the matching site. Keep Daodan's local changes
   until their cases pass with the upstream replacement. Never execute a scanned project.
3. For names, marks, sites and categories use the source pins or `registry-additions.json`. Check joins,
   collisions and provenance. Keep detection signals out of metadata. Review dependency inventory and
   advisory coverage under the root step 9 rule. List credential formats and gaps for `secret-catalog`.
4. Run builds and tests in GitHub Actions. For runtime changes use the exact Stack Analyzer artifact,
   check the digest, align both package versions, archive and launcher pins, and refresh dependents
   together. Use Modal for the real-tool proof. Review the final packaged CLI comparison.
5. Report the upstream revision, accepted and deferred changes with reasons, technology IDs gained or lost,
   changes to evidence, marks, dependency and secret coverage, and the run links. Record the review date
   and rollback set. Keep release and merge decisions with the owner.

Keep every shipped tech ID in the [credential review](../../benchmarks/secret-detection/README.md#stack-analyzer-credential-probes).
Choose a direct fixture, a precise shared case, the component's consumer role, or pending evidence.
Check renamed and deleted IDs in both directions. Never transfer coverage on the strength of a name.
