# Select reviewers from dependency consumers

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

A dependency update can change the behaviour of an unchanged view. For example, a build
plugin may omit a default resource that an error view uses outside its provider. A review
of the dependency declaration needs the specialist who understands that view. No symbol
in the application has to change.

A manifest already raises the rigor of a branch review. The language and framework
selectors, however, took their paths from changed production files. On two manifest-only
projections neither nominated the UI specialist. A second loss was possible when the
coordinator chose a team and replaced all obligations supported solely by the roster.

## Decision

Use the dependency facts and import graph of the existing maps during changeset
preparation. Keep selection, reading and the eligibility of findings separate.

- `daodan/core/review_dependencies.py` compares the recorded requests and pins at
  the changed sites. It follows candidate production imports in reverse from consumers
  in the declaring unit. Each additional file has a shortest witness.
- `review_roster.dependency_signals` applies the existing language, technology and path
  rules to those files. When a comparison is unavailable, the candidate's bound stack
  can still identify the manifest's unit. Record the missing proof and the weaker basis.
- `review_roster.specialist_obligations` supplies evidence independent of the automatic
  roster. A replacement team retains the required members. The existing candidate and
  scope rules govern evidenced exclusions.
- `composition.bind` passes the relevant source locations to the jobs that own those
  members after composition. The original changeset defines which findings are eligible.

## Alternatives considered

- Run every specialist on every manifest. This adds work for unrelated workspaces.
- Match package names against a list of reviewers. A general library can serve different
  contracts in different applications. Names also miss local aliases.
- Rely on a coordinator to reconstruct import chains manually. The same change then
  receives different coverage depending on the coordinator's choice of searches.
- Treat every reachable file as changed. This would turn a targeted review into an audit
  of pre-existing defects outside the request.

## Consequences

The map comparison reads two local snapshots and requires a fresh candidate. A sparse
map, an unsupported package manager or a dynamic loader can leave an unexplained use.
The reviewer follows up on those gaps. Static reachability determines where to look.
Establishing a defect still requires a reachable trigger, a violated contract and a
consequence. A popular library may enlarge the reading scope substantially. Light
continues to dispatch one job.

## Evidence

- [Selection comparison and limits](../../benchmarks/review-dependencies/README.md)
- [Selection, handoff and CLI cases](../../tests/test_review_dependencies.py)
- [Data flow and failure modes](../architecture/services/review.md#dependency-changes)

## Related

- [Run the light review as one job with folded specialists](2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md)
