# Code Review

Input: uncommitted edits, recent commits, a pull request, a branch diff, or a request in words. Output: the structured review of review-quality-gates `references/code-review-output.md`, with confidence-scored findings; PR comments only under `--auto-comment` per `references/code-review-delivery.md` of review-method.

## CRITICAL RULES

1. **Always review in context.** Read full files, not just diffs. Understand what the code does before judging changes.
2. **Score every finding.** Each finding gets a confidence score (0-100) indicating how certain you are it's a real issue.
3. **Check CLAUDE.md compliance.** If the project has a CLAUDE.md, verify changes follow its conventions.
4. **Never enter plan mode.** Execute immediately.
5. **Run agents in parallel.** Fire all review agents in a single response.
6. **Review the target as given, whatever its kind.** Resolve the target kind through `references/candidate-grounding.md` before Step 1. A document, a plan or a specification is reviewed for what it claims about the code and for what it would make the code do; nothing is skipped for its extension.

## Step 0: Pre-Review Skip Check (PR only)

If `$ARGUMENTS` contains a PR number (Case C), run a quick eligibility check **before** gathering any context. Launch a **haiku** agent that checks:

```bash
# Fetch PR metadata
gh pr view <N> --json state,isDraft,author,title,labels

# Check for prior Claude comments
gh pr view <N> --comments --json comments --jq '.comments[].author.login'
```

**Skip the review and stop** if ANY of these are true:
- PR state is `CLOSED` or `MERGED`
- PR is a draft (`isDraft: true`)
- PR is trivial/automated: author is a bot, title matches version-only bumps (`chore(deps):`, `bump *`, `Merge branch`), or has label `skip-review`
- Claude has already commented on this PR (check for `claude` or `github-actions[bot]` with Claude-style review content in comments)

**Still review** Claude-generated PRs (author is Claude but content is real code).

If skipped, print the reason and stop:
```
Skipping review: [PR is closed / PR is draft / PR is trivial / Already reviewed]
```

If not a PR review (Cases A, B, D, E), skip this step entirely.

---

## Step 1: Identify Review Target

**Caller-bound candidate takes precedence.** When the caller supplies resolved
scope, baseline and candidate bindings, validate them through review-preparation
and review exactly that candidate. Derive changed paths and before/after content
from the captured baseline and candidate, including newly created untracked files;
Git's tracked-file lists alone do not enumerate this target. If baseline content
cannot be recovered, declare the comparison gap and do not substitute HEAD~1 or a
branch diff. If the candidate equals the supplied baseline, report no changes in
that scope rather than reviewing an unrelated commit. Continue Step 1b/Step 2 with
the supplied target and its evidence, without running Cases A-E below.

For standalone calls without a caller-bound candidate, determine what to review
from `$ARGUMENTS` using this priority:

**Case W -- `$ARGUMENTS` is a request in words** (a module, feature, function,
error or domain term, not a path, PR, branch or flag): resolve it to files with
"Request to files" in `references/team-review.md` of this skill. `clarify` holds
only the part that depends on its question while the clear part runs; `partial`
continues with the files found and keeps the gap for the report. The files are reviewed as current content (Step 1b takes the
intent from the request itself); Cases A-E do not apply.

**Case A -- Uncommitted/staged changes exist** (no explicit PR or branch arg):

```bash
git diff --name-only          # unstaged changes
git diff --cached --name-only # staged changes
```

If either has results, use uncommitted changes as the review target. The diff source is "uncommitted changes".

**Case B -- `--commits N` flag provided:**

Use `git diff HEAD~N..HEAD` as the review target. The diff source is "last N commits".

**Case C -- PR number provided** (e.g. `42`, `#42`):

```bash
gh pr view 42 --json number,title,body,baseRefName,headRefName,files
gh pr diff 42
```

**Case D -- `--branch <name>` provided:**

```bash
git log main..<branch> --oneline
git diff main...<branch>
```

**Case E -- No arguments, no uncommitted changes:**

Detect current branch and compare against main/master:

```bash
CURRENT=$(git branch --show-current)
BASE=$(git symbolic-ref refs/remotes/origin/HEAD 2>/dev/null | sed 's@^refs/remotes/origin/@@' || echo "main")
git diff ${BASE}...${CURRENT}
```

If the branch is main/master with no diff, fall back to last commit (`HEAD~1..HEAD`).

### Partition the target by kind

Apply section 1 of `references/candidate-grounding.md` to every file in the
target. Source files, stylesheets, markup and contract files are the
`changeset`; manifests and lockfiles activate the `dependencies` dimension;
Markdown, text and reStructuredText files are a `plan`, a `spec` or a `doc`
and get their own scope and roster; images and generated files are listed and
not reviewed. Prepare each kind present, with one brief and one ledger.

If no file falls in any kind, say so and stop.

### Activate mechanical review guard

After Step 1 has resolved the target (and captured any uncommitted diff), activate the mechanical `PreToolUse` guard before reading files or dispatching workers:

```bash
daodan review_guard write --out .team-review/guard.json --root <target_root> --writable .team-review
```

This scans `<target_root>` under Daodan's `Perimeter` with **Secretlint** (`secret_mask`), automatically populating `forbidden_paths` with the files it flags so `Read`/`Grep`/`Write` cannot open them or write outside `.team-review/`. Record any Secretlint-flagged paths (path and rule ID only, never secret contents) or Secretlint gap in the review output; close the guard in Step 5 before any Fix Loop (`daodan review_guard close --guard .team-review/guard.json`).

## Step 1b: Intent Discovery

Before diving into file contents, understand **what the change is trying to accomplish**. Run a single bash call:

```bash
echo "BRANCH:" && git rev-parse --abbrev-ref HEAD && echo "COMMITS:" && git log --oneline ${MERGE_BASE:-HEAD~1}..HEAD
```

Combined with conversation context (user description, PR title/body if available), write a 2-3 line intent summary:

```
Intent: Simplify tax calculation by replacing the multi-tier rate lookup
with a flat-rate computation. Must not regress edge cases in tax-exempt handling.
```

**Pass this intent to every agent** in Step 3. Intent shapes how hard each reviewer looks -- a "fix typo" intent means less scrutiny than a "rewrite auth middleware" intent.

**When intent is ambiguous:** Ask one question: "What is the primary goal of these changes?" Do not proceed until intent is established.

## Step 2: Gather Context

For each changed code file:

1. **Read the full file** -- understand surrounding context
2. **Get the diff** -- know exactly what changed
3. **Get recent commit history for changed files** -- understand the business context behind the code

```bash
git log -n 5 --oneline <file>
```

4. **Check for past PR comments** on the same files (if reviewing a PR):

```bash
gh api repos/{owner}/{repo}/pulls/{number}/comments --jq '.[].path' | sort -u
```

5. **Read CLAUDE.md** if it exists -- note project conventions, naming rules, patterns

6. **Codebase Map** -- with `coverage` (`references/composition.md`), bind `map` to the `changes.json` of the map-freshness gate (`references/candidate-grounding.md`): `composition bind` lists the run's code-review documents on each discovery job, and `account` keeps open every file of a job that lists them in neither `read` nor `partial`. Copy no map excerpt into a prompt and never narrow a worker's reads below its job record. Under `--no-context`, or without a usable run, bind `"map": null` and state why. Without `coverage`, no job carries map documents.

7. **Flow units** (with a bound `map`, unless `--no-flow-units`) -- group the files by the flows the map found:

```bash
daodan flows units <run-folder>/snapshot/manifest.sqlite --perimeter <target> --limit <coverage.budget> > UNITS.json
```

Repeat `--perimeter` for each folder of the perimeter, and bind `coverage.units` to the path of `UNITS.json`, without copying its content: `composition bind` groups each flow's files in one job and gives every job that holds one end of a cut link that link (`cut_links`) and the file of its other end (`context_paths`). A command that exits 1 printed the reason the run cannot be queried: bind without `units` and state it as a gap. Under `--no-context` or `--no-flow-units` no units are bound.

8. **Map queries** (with a bound `map`, unless `--no-map-tools`) -- `composition bind` writes the map's run on each discovery job that carries the map (`map_run`), and such a job is dispatched on `senior-review:isolated-worker-map`, the worker that may also call `codebase_map_graph` and `codebase_map_trace` on that run. Under `--no-map-tools` bind `"map_tools": false`: no job carries `map_run` and every job runs on `senior-review:isolated-worker`. Under `--no-context`, or with `"map": null`, there is no run to query: bind no `map_tools`.

## Step 2b: Large Change Set Handling

Before proceeding, check the total size of changed code:

```bash
git diff --shortstat  # or the equivalent for the detected diff source
```

If total changed lines exceed 500, batch the files into groups of 3-5 files per agent invocation. Run each batch sequentially, consolidating findings across batches before scoring. This prevents context window overflow and "lost in the middle" attention degradation.
