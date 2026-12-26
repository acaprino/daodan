"""One blind Senior Review of a case's repository, by Claude Code without a person, in a Modal VM with Kiri.

    modal run benchmarks/review-recall/modal_review.py --case CASE.json --configuration map-docs --model MODEL --out RUN_DIR

Only the case's `source` (repository and commit) enters the VM: its defects stay on the machine that starts the run.
Modal is no longer used: this script waits for its conversion (docs/backlog.md, section 8). A tree with changes under
`daodan/`, `plugins/` or this folder is refused, so `run.json` always names the code that ran.

In the VM, as root: the checkout (its remote removed, so no later commit can be fetched), the run, Daodan's static
pipeline (`run_commands="none"`) and Secretlint. Then, as the unprivileged user `runner` in the project's folder,
two `claude -p` sessions with the two plugins of this repository: the map skill on that run, then the review skill.
A session loads only the user's settings, so the hooks of the case's own `.claude/` never run outside Kiri; a case
with a root `.mcp.json` is refused for the same reason. RUN_DIR receives `run.json` (what `score.py` reads), the
two sessions' event streams, and `final-report.json` with its HTML and Markdown reports when the review wrote them. The
map covers the whole repository; the review covers the case's `target` (`.` unless the case names a folder).

A run that is not the configuration it claims is `invalid` (README, `## Method`). The prepared review the bind wrote
and the review's stream say what it was: `run.json` keeps the bound map, each discovery job's map documents, the ones
its workers did not Read and the share of workers that read them all, then the files at the other end of each job's
cut links and the share of them its workers Read, the files of each job's record its workers' briefs do not name
and the files each worker Read (`map_use`), the pairs of files a link of the map joins (`linked`) and, for each entry
point, those the links of its flow join (`flows`), and the reasons a run is not what it claims (`not_as_claimed`).

Secrets: `--llm-secret NAME` (default `claude-code`) gives ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN, which Claude
Code reads itself; `--git-secret NAME` names one that gives CASE_GIT_TOKEN, for a private repository. The token
serves the checkout alone and never reaches a session. `--endpoint PROFILE` (a profile of
`.mukade/endpoints.json`, with `--llm-secret daodan-llm`) sends both sessions to that gateway's `/v1/messages` with
its model for every alias; `--model` is then the profile's. Claude Code prices a model it does not know at Opus's
price, so `cost_usd` is not what the gateway bills and `--max-usd` stops a session on that price.

A launcher that stops before its run ends (a closed terminal, a restarted machine) leaves the VM working, and paid,
until its limit: the same command with `--attach SANDBOX` (the id the launcher printed) waits for that VM's result and
collects it as the launcher would have, then ends the VM. `run.json` names the commit checked out where it is given.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DRIVER = "/repo/benchmarks/review-recall/modal_review.py"
MARKER = "DAODAN_REVIEW_RECALL_VM"
CLAUDE_CODE = "2.1.302"  # pinned: from this version `claude -p` denies what no rule allows unless a mode is passed
CLAUDE = "/home/runner/.local/bin/claude"
RUN_ID = "review"
SESSION_LIMIT = 3 * 3600
LIMIT = 2 * SESSION_LIMIT + 2 * 3600  # the driver's: checkout, pipeline and both sessions
WORK = Path("/work")
ASKED = (" Nobody can answer a question during this session: where the skill would ask, take the option it"
         " recommends and say which one you took.")
MAP = (f"/codebase-map:map . --resume-from --run-name {RUN_ID} The run `{RUN_ID}` already holds the snapshot and"
       " the static analysis of the whole project: complete its map, link rules included." + ASKED)
REVIEW = ("/senior-review:review-method {target} {flags} Review the whole current content of `{target}` (`full` basis),"
          " not a change. Save the final-report record as final-report.json and render the HTML report." + ASKED)
# Each configuration adds one thing to the one before it. The review binds the flow units and the map queries by
# itself with a bound map: `map-docs` and `flow-groups` withhold them.
FLAGS = {"source-only": "--no-context", "map-docs": "--no-flow-units --no-map-tools", "flow-groups": "--no-map-tools",
         "map-queries": ""}
# A case that names its reviewers has them in every run: the review's own choice changes from run to run.
ONLY = " --reviewers {names}: use these reviewers and no other."
# `--sessions-here`: the VM does the static analysis alone and the two sessions run on the machine that started the
# run, with the model that machine reaches. A session there keeps of its environment the model's address and
# credential and the way out, and nothing else: no token of that machine reaches a reviewer.
HERE = "REVIEW_SESSIONS_HERE"
KEPT = ("PATH", "ANTHROPIC_BASE_URL", "ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_SESSION_INGRESS_TOKEN_FILE",
        "HTTPS_PROXY", "https_proxy", "NO_PROXY", "no_proxy", "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE",
        "DAODAN_SHARED_DIR")
STATIC = WORK / "static.json"
PACKED = WORK / "static.tar.gz"
MAP_WORKER = "isolated-worker-map"  # the agent of a job with `map_run` (plugins/senior-review/roles)
# A reviewer that searches the web could meet the case's defects: the review reads the checkout and the map only.
NO_WEB = ("WebSearch", "WebFetch")
PLUGINS = ("codebase-map", "senior-review")
TOKENS = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")
PREPARED = "daodan/prepared-review/v1"  # composition.SCHEMA: the file `composition bind --out` writes
MAX_PREPARED = 64 << 20  # bytes: a larger JSON file is not read looking for it
MAX_BRIEF = 1 << 20  # bytes: a larger file a prompt names is not read as the worker's brief


def checkout(project: Path, source: dict) -> None:
    """The commit alone, fetched by URL: no remote is left to fetch the commits after it."""
    token = os.environ.pop("CASE_GIT_TOKEN", None)
    header = (["-c", "http.extraHeader=Authorization: Basic "
               + base64.b64encode(f"x-access-token:{token}".encode()).decode()] if token else [])
    git_env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0",
               "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    git = ["git", "-c", f"core.hooksPath={os.devnull}"]
    project.mkdir(parents=True)
    for command in ([*git, "init", "-q"], [*git, "config", "core.autocrlf", "false"],
                    [*git, *header, "fetch", "-q", "--depth", "1", source["repo"], source["commit"]],
                    [*git, "checkout", "-q", "FETCH_HEAD"]):
        subprocess.run(command, cwd=project, env=git_env, check=True)
    (project / ".git" / "FETCH_HEAD").unlink(missing_ok=True)


def stream_events(stream: Path):
    """The objects of a session's stream, one per line; a line that is not one is skipped."""
    with stream.open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict):
                yield event


def parse(stream: Path) -> dict:
    """What a session's stream says: the plugins and servers it loaded, the tools it called, the hooks that ran, and
    its result."""
    init, result, tools, hooks, turns = {}, {}, Counter(), Counter(), 0
    for event in stream_events(stream):
        if event.get("type") == "system" and event.get("subtype") == "init" and not init:
            init = event
        elif event.get("type") == "result":
            # A session that waits on background subagents ends one turn per wake-up, each with its own
            # `num_turns`; cost and `modelUsage` are cumulative, so the last result carries them.
            result, turns = event, turns + int(event.get("num_turns") or 0)
        elif event.get("type") == "system" and str(event.get("subtype") or "").startswith("hook"):
            # A guard's refusal is a response whose outcome is `error`: kept apart from the allowed calls.
            hooks[":".join(str(part) for part in (event.get("subtype"), event.get("hook_name") or "?",
                                                   event.get("outcome")) if part)] += 1
        elif event.get("type") == "assistant":
            for part in (event.get("message") or {}).get("content") or ():
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    tools[str(part.get("name"))] += 1
    plugins = sorted({str(p.get("name") if isinstance(p, dict) else p) for p in init.get("plugins") or ()})
    servers = {str(s.get("name")): s.get("status") for s in init.get("mcp_servers") or () if isinstance(s, dict)}
    usage = result.get("modelUsage") if isinstance(result.get("modelUsage"), dict) else None
    return {
        "plugins": plugins, "plugin_errors": init.get("plugin_errors") or [], "mcp_servers": servers,
        # A server still `pending` when the session opened has connected if the session then called its tools.
        "loaded": all(name in plugins for name in PLUGINS)
        and (any("codebase-map" in name and status == "connected" for name, status in servers.items())
             or any(name.startswith("mcp__") and "codebase-map" in name for name in tools)),
        "subtype": result.get("subtype"), "is_error": result.get("is_error"), "turns": turns,
        "cost_usd": result.get("total_cost_usd"),
        # `usage` counts the main loop alone; `modelUsage` counts every subagent too.
        "tokens": sum(int(row.get(key) or 0) for row in usage.values() if isinstance(row, dict) for key in TOKENS)
        if usage else None,
        "tools": dict(tools.most_common()), "hooks": dict(hooks.most_common()),
        "answer": str(result.get("result") or "")[-2000:],
    }


def prepared_review(folders: tuple[Path, ...], since: float) -> dict | None:
    """The newest prepared review written after `since`, known by its schema: the coordinator names the bind's
    `--out`, in the project or in /tmp. One that binds a coverage, the review of the target's content, comes before
    a newer one that binds none: a review also binds the documents it finds in the target on their own (trial 14)."""
    newest: dict[bool, tuple[float, dict]] = {}
    for folder in folders:
        for path in folder.rglob("*.json"):
            try:
                stat = path.stat()
                if ".git" in path.parts or stat.st_mtime < since or stat.st_size > MAX_PREPARED:
                    continue
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(payload, dict) and payload.get("schema") == PREPARED:
                covers = isinstance(payload.get("coverage"), dict)
                if covers not in newest or stat.st_mtime > newest[covers][0]:
                    newest[covers] = (stat.st_mtime, payload)
    found = newest.get(True) or newest.get(False)
    return found[1] if found else None


def file_pairs(links: dict) -> list[list[str]]:
    """The pairs of different files a link joins (`flows.cached_links`): the two ends of an edge, and a store's
    writers with its readers. An end that is no symbol of a file (a module) joins nothing."""
    def files(symbols) -> set[str]:
        return {symbol.split("::", 1)[0] for symbol in symbols if "::" in symbol}

    pairs = {(a, b) for edge in links.get("edges") or () for a in files([edge["from"]]) for b in files([edge["to"]])}
    pairs |= {(a, b) for store in (links.get("stores") or {}).values()
              for a in files(store.get("writes") or ()) for b in files(store.get("reads") or ())}
    return sorted([*pair] for pair in {tuple(sorted(pair)) for pair in pairs if pair[0] != pair[1]})


def brief_text(prompt: str, read: list[str], record: set[str], root: Path) -> str:
    """What a worker was told: its prompt, and the files the prompt names that the worker Read (a coordinator
    writes a long brief to a file). A file of the job's own record is source, not brief. Paths in it are written
    from the project's root."""
    prefix = str(root) + os.sep
    texts = [prompt]
    for path in dict.fromkeys(read):
        if path.removeprefix(prefix) in record or not (path in prompt or path.removeprefix(prefix) in prompt):
            continue
        try:
            if os.path.isfile(path) and os.path.getsize(path) <= MAX_BRIEF:
                texts.append(Path(path).read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
    return "\n".join(texts).replace(prefix, "")


def names(text: str, file: str) -> bool:
    """A brief is prose with no grammar to parse: a path is named where no character that continues a path
    stands on either side of it."""
    return re.search(r"(?<![\w./-])" + re.escape(file) + r"(?![\w/-])", text) is not None


def map_use(stream: Path, prepared: dict | None) -> dict:
    """How the review's discovery workers used the map. A worker is a subagent, its events carrying the id of the
    call that started it (`parent_tool_use_id`); a discovery worker is one that wrote the result of a discovery job
    of the prepared review (`output_path`). For each such job: its map documents, the workers that wrote its result
    and the documents each of them did not Read. `map_read_rate` is the share of the workers of the jobs that carry
    the map that read each of their documents, None where no such worker wrote; `map_reads` counts the discovery
    workers' Reads under `.daodan/map/`, a run's folder or the published mirror. A job's `cut_files` are the files at
    the other end of its `cut_links`; `cut_read_rate` is the share of them its workers Read, over every worker of a
    job that has some. A job's `agents` are the agents its workers ran on (`subagent_type` of the call that started
    each); `map_tools` says the bind gave some job the map's run to query (`map_run`), `map_queries` counts the
    discovery workers' calls of a map tool and `uncertain_queries` those that asked for uncertain alternatives.
    A job's `paths` and `context` are its record's, `read` the project's files each of its workers Read, and
    `unbriefed` the files of its record (paths, context and `cut_files`) a worker's brief does not name
    (`brief_text`); `brief_rate` is the share of those files the briefs name, over every worker. `roles` are the
    reviewers of the discovery jobs, as the bind recorded them."""
    root = Path(((prepared or {}).get("coverage") or {}).get("root") or WORK / "project")

    def where(path: str) -> str:
        return os.path.normpath(root / path)  # an absolute path stays itself; a relative one is the project's

    jobs = [job for job in (prepared or {}).get("jobs") or ()
            if isinstance(job, dict) and job.get("input_mode") == "independent" and "paths" in job]
    owner = {where(job["output_path"]): job["job_id"] for job in jobs if job.get("output_path")}
    reads: dict[str, list[str]] = {}
    writers: dict[str, set[str]] = {}
    agents: dict[str, str] = {}
    prompts: dict[str, str] = {}
    queries: dict[str, list[bool]] = {}
    for event in stream_events(stream):
        worker, message = event.get("parent_tool_use_id"), event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for part in content if isinstance(content, list) else ():
            arguments = part.get("input") if isinstance(part, dict) else None
            if not isinstance(arguments, dict) or part.get("type") != "tool_use":
                continue
            if isinstance(arguments.get("subagent_type"), str) and part.get("id"):
                agents[part["id"]] = arguments["subagent_type"]  # the call that starts a worker is the worker's id
                prompts[part["id"]] = str(arguments.get("prompt") or "")
            if not worker:
                continue
            if "__codebase_map_" in str(part.get("name")):
                queries.setdefault(worker, []).append(arguments.get("uncertain") is True)
            if not isinstance(arguments.get("file_path"), str):
                continue
            path = where(arguments["file_path"])
            if part.get("name") == "Read":
                reads.setdefault(worker, []).append(path)
            elif part.get("name") == "Write" and path in owner:
                writers.setdefault(owner[path], set()).add(worker)
    tree, prefix = where(".daodan/map") + os.sep, str(root) + os.sep
    discovery = {worker for ids in writers.values() for worker in ids}
    bound = (prepared or {}).get("map")
    rows = []
    given = whole = ends = followed = recorded = briefed = 0
    for job in jobs:
        documents = [document["path"] for document in job.get("map") or () if isinstance(document, dict)]
        workers = sorted(writers.get(job["job_id"], ()))
        unread = {worker: [document for document in documents if where(document) not in reads.get(worker, ())]
                  for worker in workers}
        if documents:
            given += len(unread)
            whole += sum(not missed for missed in unread.values())
        # A cut link is a flow's edge (two `file::symbol` ends) or a store's writer and readers (composition.py).
        cut_files = sorted({file for link in job.get("cut_links") or () if isinstance(link, dict)
                            for file in (*(end.partition("::")[0] for end in link.get("edge") or ()),
                                         *filter(None, [link.get("writer_file")]), *(link.get("reader_files") or ()))
                            } - set(job["paths"]))
        cut_unread = {worker: [file for file in cut_files if where(file) not in reads.get(worker, ())]
                      for worker in workers}
        ends += len(cut_files) * len(workers)
        followed += sum(len(cut_files) - len(missed) for missed in cut_unread.values())
        context = [path for path in job.get("context_paths") or () if isinstance(path, str)]
        record = {*job["paths"], *context, *cut_files}
        told = {worker: brief_text(prompts.get(worker, ""), reads.get(worker, []), record, root) for worker in workers}
        unbriefed = {worker: [file for file in sorted(record) if not names(text, file)]
                     for worker, text in told.items()}
        recorded += len(record) * len(workers)
        briefed += sum(len(record) - len(missed) for missed in unbriefed.values())
        rows.append({"job_id": job["job_id"], "documents": documents, "workers": len(unread),
                     "paths": job["paths"], "context": context,
                     "read": {worker: sorted({path.removeprefix(prefix) for path in reads.get(worker, ())
                                              if path.startswith(prefix)}) for worker in workers},
                     "unbriefed": {worker: missed for worker, missed in unbriefed.items() if missed},
                     "map_run": job.get("map_run"), "agents": sorted({str(agents.get(worker)) for worker in workers}),
                     "unread": {worker: missed for worker, missed in unread.items() if missed},
                     "cut_files": cut_files,
                     "cut_unread": {worker: missed for worker, missed in cut_unread.items() if missed}})
    return {"prepared": prepared is not None,
            "roles": sorted({job["role"] for job in jobs if isinstance(job.get("role"), str)}),
            "flow_units": bool(((prepared or {}).get("coverage") or {}).get("flow_units")),
            "cut_read_rate": followed / ends if ends else None,
            "brief_rate": briefed / recorded if recorded else None,
            "map_tools": any(job.get("map_run") for job in jobs),
            "map_queries": sum(len(queries.get(worker, ())) for worker in discovery),
            "uncertain_queries": sum(sum(queries.get(worker, ())) for worker in discovery),
            "map": {"run_id": bound.get("run_id"), "recommendation": bound.get("recommendation"),
                    "documents": [document.get("path") for document in bound.get("documents") or ()]}
            if isinstance(bound, dict) else None,
            "jobs": rows, "discovery_workers": len(discovery), "map_read_rate": whole / given if given else None,
            "worker_reads": sum(len(reads.get(worker, ())) for worker in discovery),
            "map_reads": sum(path.startswith(tree) for worker in discovery for path in reads.get(worker, ()))}


def linked(manifest: Path) -> tuple[list[list[str]], dict[str, list[list[str]]]]:
    """The pairs of files the run's links join, with the link rules the map session recorded or none; and for each
    entry point the pairs the links of its flow join (`flows.trace`, `from`), left out when the flow stays in one
    file."""
    from daodan.core import flows
    rules = manifest.with_name("flow-rules.json")
    links = flows.cached_links(manifest, flows.load_rules(rules) if rules.is_file() else [])
    traced = {symbol: file_pairs({"edges": flows.trace(links, symbol, "from")["edges"]})
              for symbol in dict.fromkeys(entry["symbol"] for entry in links["entries"])}
    return file_pairs(links), {symbol: pairs for symbol, pairs in traced.items() if pairs}


def as_claimed(configuration: str, use: dict, reviewers: list[str] | tuple[str, ...] = ()) -> list[str]:
    """Why the review is not the configuration it claims; none when it is. `source-only` binds no map and no discovery
    worker reads one. `map-docs`, and `flow-groups` and `map-queries` after it, give the map to every discovery job.
    Only `flow-groups`, and `map-queries` after it, bind the units of `flows units`. Only `map-queries` gives the jobs
    the map's run to query, each on the worker that can; in the others no
    discovery worker calls a map tool. Whether the workers read the map or the other end of a cut link, whether they
    asked the map anything, and whether a worker delivered at all, is the review's outcome (`map_read_rate`,
    `cut_read_rate`, `map_queries`, the coverage), not its configuration. The `reviewers` a case names are the
    reviewers of the discovery jobs, no more and no fewer."""
    if not use["prepared"]:
        return ["no prepared review was written after the review started"]
    bound = sorted(role.rpartition(":")[2] for role in use["roles"])  # a catalog identity is `plugin:role`
    units = [f"the bind bound the reviewers {', '.join(bound) or 'none'}, the case names "
             f"{', '.join(sorted(reviewers))}"] if reviewers and bound != sorted(reviewers) else []
    if use["flow_units"] and configuration in ("source-only", "map-docs"):
        units.append("the bind bound flow units")
    if configuration != "map-queries":
        units += (["the bind gave the jobs the map's run to query"] if use["map_tools"] else []) + (
            [f"discovery workers called a map tool {use['map_queries']} times"] if use["map_queries"] else [])
    if configuration == "source-only":
        return units + ([f"the bind bound map run {use['map']['run_id']}"] if use["map"] else []) + (
            [f"discovery workers read the map {use['map_reads']} times"] if use["map_reads"] else [])
    if not use["map"]:
        return ["the bind bound no map"]
    if not use["jobs"]:
        return ["the prepared review has no discovery job"]
    if configuration != "map-docs" and not use["flow_units"]:
        units.append("the bind bound no flow units")
    if configuration == "map-queries":
        units += ["the bind gave no job the map's run to query"] if not use["map_tools"] else [
            f"{job['job_id']} ran on {agent}" for job in use["jobs"] if job["map_run"]
            for agent in job["agents"] if agent.rpartition(":")[2] != MAP_WORKER]
    return units + [f"{job['job_id']} carries no map" for job in use["jobs"] if not job["documents"]]


def review_prompt(target: str, configuration: str, reviewers: list[str] | tuple[str, ...] = ()) -> str:
    """The review session's request: the configuration's flags, and the reviewers when the case names them."""
    flags = FLAGS[configuration] + (ONLY.format(names=",".join(reviewers)) if reviewers else "")
    return REVIEW.format(target=target, flags=flags.strip())


def gateway(environ: dict) -> list[str]:
    """The `env` words that send Claude Code to an Anthropic-compatible gateway (`--endpoint`, a profile of
    `.mukade/endpoints.json`): every model alias, subagents' included, names the gateway's model, and compaction and
    output follow its window. None without an endpoint, so Claude Code reads its own key from the secret."""
    url = environ.get("REVIEW_GATEWAY_URL")
    if not url:
        return []
    model = environ["REVIEW_GATEWAY_MODEL"]
    return [f"ANTHROPIC_BASE_URL={url}", f"ANTHROPIC_AUTH_TOKEN={environ[environ['REVIEW_GATEWAY_KEY_ENV']]}",
            *(f"ANTHROPIC_DEFAULT_{size}_MODEL={model}" for size in ("OPUS", "SONNET", "HAIKU")),
            f"CLAUDE_CODE_SUBAGENT_MODEL={model}",
            f"CLAUDE_CODE_AUTO_COMPACT_WINDOW={environ['REVIEW_GATEWAY_WINDOW']}",
            f"CLAUDE_CODE_MAX_OUTPUT_TOKENS={environ['REVIEW_GATEWAY_OUTPUT']}"]


def session(project: Path, label: str, prompt: str, model: str, limit: int, max_usd: float) -> dict:
    """One `claude -p` session as `runner`, its stream in WORK. `timeout` ends claude through runuser; whatever of
    runner's is left (a server, a hook's refresh) is ended before the next session starts. With HERE the session
    is this user's, in a session of its own and with the variables of KEPT alone; its process group is ended."""
    started = time.monotonic()
    stream, errors = WORK / f"{label}.jsonl", WORK / f"{label}.stderr"
    here = bool(os.environ.get(HERE))
    # IS_SANDBOX: Claude Code refuses to skip permissions as root anywhere else.
    who = (["env", "-i", "IS_SANDBOX=1", *(f"{name}={os.environ[name]}" for name in KEPT if name in os.environ)]
           if here else ["runuser", "-u", "runner", "--", "env", "-u", "CASE_GIT_TOKEN"])
    command = ["timeout", "-k", "60", str(limit), *who, "HOME=/home/runner", "DISABLE_AUTOUPDATER=1",
               *gateway(os.environ),
               # The fork subagent is on by default only in `-p`: off, as in an interactive session.
               "CLAUDE_CODE_FORK_SUBAGENT=0",
               # `-p` stops background subagents after 10 idle minutes: a review wave can be quieter than that.
               f"CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS={limit * 1000}",
               # Hook events show whether the review guard ran: a hook that allows leaves no other trace.
               CLAUDE, "-p", prompt, "--output-format", "stream-json", "--verbose", "--include-hook-events",
               "--model", model,
               "--max-budget-usd", f"{max_usd:.2f}", "--setting-sources", "user",
               "--plugin-dir", "/repo/plugins/codebase-map", "--plugin-dir", "/repo/plugins/senior-review",
               "--dangerously-skip-permissions", "--disallowedTools", *NO_WEB]
    with stream.open("wb") as out, errors.open("wb") as err:
        process = subprocess.Popen(command, cwd=project, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                   start_new_session=here)
        code = process.wait()
    if here:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        subprocess.run(["pkill", "-KILL", "-u", "runner"], check=False)
    return {"label": label, "exit": code, "timed_out": code in (124, 137), "limit": limit,
            "seconds": round(time.monotonic() - started, 1), **parse(stream),
            "stderr": errors.read_text(encoding="utf-8", errors="replace")[-2000:]}


def written_after(project: Path, name: str, since: float) -> Path | None:
    found: list[tuple[float, Path]] = []
    for path in project.rglob(name):
        try:
            st = path.stat()
        except OSError:
            continue
        if stat.S_ISREG(st.st_mode) and st.st_mtime >= since:
            found.append((st.st_mtime, path))
    return max(found, key=lambda item: item[0])[1] if found else None


def analysis(project: Path, source: dict) -> dict:
    """The checkout, unless the project came with the run (`--sessions-here`), and Daodan's static analysis of it in
    Kiri: its `static` account, or the `state` and `cause` that end the run before a session."""
    os.environ["DAODAN_SHARED_DIR"] = "/cache/daodan"
    from daodan.core import mcp_service, pipeline, secret_mask
    from daodan.core.container import Gap

    if not project.exists():
        checkout(project, source)
    if (project / ".mcp.json").exists():
        return {"state": "refused", "cause": "the case has a root .mcp.json: Claude Code would start its servers"
                " on the VM, outside Kiri"}
    Path("/cache/daodan").mkdir(parents=True, exist_ok=True)
    mcp_service.MapService(project).create_run(".", RUN_ID, engine=False)
    manifest = project / f".daodan/map/runs/{RUN_ID}/snapshot/manifest.sqlite"
    events: list[dict] = []
    # Every public host is answered «once», for this analysis alone (AGENTS.md, «Approvazioni di rete nei test Kiri»).
    steps = pipeline.run(manifest, [events.append], run_commands="none", allow_all_hosts=True)
    data = [event.get("data") if isinstance(event.get("data"), dict) else {} for event in events]
    static = {"failed": {name: step for name, step in steps.items() if isinstance(step, dict) and step.get("failed")},
              "gaps": [one["gap"] for one in data if one.get("gap")][:200],
              "network": [answer for one in data for answer in one.get("answers") or ()]}
    try:
        secret_mask._engine()  # the map's answers and the review's reads go through it: its rules load before paying
    except Gap as gap:
        return {"state": "blocked", "cause": f"secret check: {gap}", "static": static}
    return {"static": static}


def measure(source: dict, configuration: str, model: str, max_usd: float, target: str,
            reviewers: list[str] | tuple[str, ...] = ()) -> dict:
    deadline = time.monotonic() + LIMIT - 900  # room to collect and print before the exec's limit
    os.environ["DAODAN_SHARED_DIR"] = "/cache/daodan"
    project = WORK / "project"
    if os.environ.get(HERE):  # the VM analysed the project and sent it back with its account
        static = json.loads(STATIC.read_text(encoding="utf-8"))
    else:
        analysed = analysis(project, source)
        if "state" in analysed:
            return analysed
        static = analysed["static"]
        subprocess.run(["chown", "-R", "runner:runner", str(project), "/cache/daodan"], check=True)
    started = time.time()
    sessions = []
    for label, prompt in (("map", MAP), ("review", review_prompt(target, configuration, reviewers))):
        limit = int(min(SESSION_LIMIT, deadline - time.monotonic()))
        if limit < 600:
            break
        sessions.append(session(project, label, prompt, model, limit, max_usd))
        if sessions[-1]["exit"] != 0 or sessions[-1]["is_error"]:
            break  # a review on a map left incomplete measures nothing and still costs
    final = written_after(project, "final-report.json", started)
    report = final.read_text(encoding="utf-8", errors="replace") if final else None
    # The skill names the page REPORT.html; a review has also written report.html.
    shown = [str(path) for path in sorted(final.parent.iterdir())
             if path.is_file() and path.name.lower() in ("report.html", "report.md")] if final else []
    bad_report = None
    if report:
        try:
            parsed = json.loads(report)
        except ValueError as error:
            parsed = None
            bad_report = f"invalid final-report.json: {error}"
        if parsed is not None and not isinstance(parsed, dict):
            bad_report = f"invalid final-report.json: expected object, got {type(parsed).__name__}"
        record = parsed if isinstance(parsed, dict) else {}
    else:
        record = {}
    retained = record.get("retained_findings") if isinstance(record.get("retained_findings"), list) else []
    findings = [{**finding, "id": str(finding.get("id") or f"F{number}")} if isinstance(finding, dict)
                else {"id": f"F{number}", "text": finding} for number, finding in enumerate(retained, 1)]
    loaded = all(one["loaded"] for one in sessions)
    failed = next((one for one in sessions if one["exit"] != 0 or one["is_error"]), None)
    known = lambda key: all(one[key] is not None for one in sessions)  # noqa: E731
    prepared = prepared_review((project, Path("/tmp")), started) if len(sessions) == 2 else None
    use = map_use(WORK / "review.jsonl", prepared) if len(sessions) == 2 else None
    mismatch = as_claimed(configuration, use, reviewers) if use else []
    pairs = flow_pairs = unlinked = None
    if use:
        try:
            pairs, flow_pairs = linked(project / f".daodan/map/runs/{RUN_ID}/snapshot/manifest.sqlite")
        except Exception as error:  # noqa: BLE001 - a paid review is not lost to an account of the map's links
            unlinked = repr(error)
    return {"configuration": configuration, "model": model, "claude_code": CLAUDE_CODE,
            "state": "invalid" if not loaded else f"{failed['label']}_failed" if failed
            else "invalid" if mismatch else "reported" if report and not bad_report and len(sessions) == 2 else "no_report",
            "cause": failed and (failed["answer"] or failed["subtype"] or f"exit {failed['exit']}")
            or "; ".join(mismatch) or bad_report or None,
            "map_use": use, "reviewers": list(reviewers), "not_as_claimed": mismatch, "linked": pairs, "flows": flow_pairs, "linked_error": unlinked,
            "findings": findings,
            "tokens": sum(one["tokens"] for one in sessions) if sessions and known("tokens") else None,
            "cost_usd": round(sum(one["cost_usd"] for one in sessions), 4) if sessions and known("cost_usd") else None,
            "seconds": round(sum(one["seconds"] for one in sessions)), "max_usd_per_session": max_usd,
            "sessions": sessions, "static": static,
            "final_report": str(final) if final else None, "report_status": record.get("status"),
            "target": target, "reports": shown}


if __name__ == "__main__":
    if os.environ.get(MARKER) != "1" or Path(__file__).resolve() != Path(DRIVER):
        raise SystemExit("use modal run benchmarks/review-recall/modal_review.py")
    if sys.argv[7:] == ["static"]:  # `--sessions-here`: the analysis alone, packed for the machine that asked
        row = analysis(WORK / "project", json.loads(sys.argv[1]))
        if "static" in row:
            STATIC.write_text(json.dumps(row["static"], default=str), encoding="utf-8")
            subprocess.run(["tar", "-C", "/", "-czf", str(PACKED), "work/project/.daodan", "work/static.json",
                            "cache/daodan"], check=True)
    else:
        row = measure(json.loads(sys.argv[1]), sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5],
                      json.loads(sys.argv[6]))
    text = json.dumps(row, default=str)  # ASCII: no line separator can split the RESULT line
    (WORK / "result.json").write_text(text, encoding="utf-8")
    print("RESULT " + text, flush=True)
else:
    import modal

    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "curl", "findutils", "iproute2", "nftables", "procps",
                          "kmod", "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .run_commands(
                 "useradd -m runner",
                 # The pipe's status is bash's: the test fails the build when the download did.
                 f"runuser -u runner -- sh -c 'curl -fsSL https://claude.ai/install.sh | bash -s {CLAUDE_CODE}'"
                 f" && test -x {CLAUDE}",
                 # The plugins' hooks, skills and MCP server call `daodan`; -P keeps the project's own modules,
                 # in the folder they start in, off the path.
                 "printf '#!/bin/sh\\nexec env PYTHONPATH=/repo python -B -P -m daodan \"$@\"\\n'"
                 " > /usr/local/bin/daodan && chmod 755 /usr/local/bin/daodan")
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
             .add_local_dir(REPO / "plugins", "/repo/plugins", copy=True)
             .add_local_file(Path(__file__), DRIVER, copy=True))
    app = modal.App("daodan-review-recall", image=image)

    def _git(*words: str) -> str:
        return subprocess.check_output(["git", "-C", str(REPO), *words], text=True).strip()

    @app.local_entrypoint()
    def main(case: str, configuration: str, model: str, out: str, max_usd: float = 30.0,
             llm_secret: str = "claude-code", git_secret: str = "", endpoint: str = "",
             sessions_here: bool = False, attach: str = ""):
        if configuration not in FLAGS:
            raise SystemExit(f"configuration must be one of {', '.join(FLAGS)}")
        if _git("status", "--porcelain", "--", "daodan", "plugins", "benchmarks/review-recall"):
            raise SystemExit("commit the changes under daodan/, plugins/ and benchmarks/review-recall/ first")
        daodan = _git("rev-parse", "HEAD")
        bound = json.loads(Path(case).read_text(encoding="utf-8"))
        source, where = bound["source"], bound.get("target", ".")
        if Path(where).is_absolute() or ".." in Path(where).parts:
            raise SystemExit("the case's target is a folder of the repository, relative to its root")
        reviewers = bound.get("reviewers", [])
        if not isinstance(reviewers, list) or not all(
                isinstance(name, str) and name.replace("-", "").isalnum() for name in reviewers):
            raise SystemExit("the case's reviewers are role names of the review's catalog, such as code-auditor")
        target = Path(out)
        target.mkdir(parents=True, exist_ok=True)
        project, packed = WORK / "project", WORK / "project.tar.gz"
        local = None  # the checkout this machine makes and sends: with --sessions-here, or without --git-secret
        scratch: Path | None = None
        box = None
        try:
            if attach:  # the VM has the project and runs the driver already
                if sessions_here:
                    raise SystemExit("--attach collects a run from its VM: --sessions-here runs the sessions here")
            elif sessions_here:  # this machine holds what the image holds, at the image's paths
                if WORK.exists() or Path("/repo").exists():
                    raise SystemExit("/work and /repo are a run's: remove them first")
                if not Path(CLAUDE).exists() or not shutil.which("daodan"):
                    raise SystemExit(f"--sessions-here needs {CLAUDE} and the `daodan` command of the image (README)")
                for name in ("daodan", "plugins"):
                    shutil.copytree(REPO / name, Path("/repo") / name, ignore=shutil.ignore_patterns("__pycache__"))
                Path(DRIVER).parent.mkdir(parents=True)
                shutil.copy(__file__, DRIVER)
                WORK.mkdir()
                checkout(project, source)  # with this machine's own access to the repository
                subprocess.run(["tar", "-C", "/", "-czf", str(packed), "work/project"], check=True)
                local = packed
            elif not git_secret:
                scratch = Path(tempfile.mkdtemp())
                checkout(scratch / "work/project", source)
                local = scratch / "project.tar.gz"
                subprocess.run(["tar", "-C", str(scratch), "-czf", str(local), "work/project"], check=True)
            boxes = modal.App.lookup("daodan-review-recall-vms", create_if_missing=True)
            secrets = [modal.Secret.from_name(name) for name in (llm_secret, git_secret) if name]
            routed = []  # an endpoint's key comes from the secret: `--llm-secret daodan-llm` for the profiles of the file
            if endpoint:
                profile = json.loads((REPO / ".mukade/endpoints.json").read_text(encoding="utf-8"))["endpoints"][endpoint]
                routed = [f"REVIEW_GATEWAY_URL={profile['base_url'].rstrip('/').removesuffix('/v1')}",
                          f"REVIEW_GATEWAY_MODEL={profile['model']}", f"REVIEW_GATEWAY_KEY_ENV={profile['key_env']}",
                          f"REVIEW_GATEWAY_WINDOW={profile['context_window']}",
                          f"REVIEW_GATEWAY_OUTPUT={profile['max_output']}"]
                model = profile["model"]
            box = modal.Sandbox.from_id(attach) if attach else modal.Sandbox.create(
                app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=LIMIT + 900, secrets=secrets)
            print("sandbox", box.object_id, flush=True)
            driver = ["env", "PYTHONPATH=/repo", f"{MARKER}=1", *routed, "python", "-B", DRIVER, json.dumps(source),
                      configuration, model, str(max_usd), where, json.dumps(reviewers)]
            read, copy = box.filesystem.read_text, box.filesystem.copy_to_local
            if attach:  # the driver writes its result last; a VM that ends first has none
                while box.poll() is None and box.exec("test", "-f", str(WORK / "result.json")).wait():
                    time.sleep(60)
                time.sleep(10)  # the driver writes the file in one call, then exits: the write ends meanwhile
                code, failure = box.poll(), "the VM ended before its driver wrote a result"
            else:
                if local:  # the driver analyses a project it finds in place
                    box.filesystem.copy_from_local(local, str(packed))
                    box.exec("tar", "-C", "/", "-xzf", str(packed)).wait()
                process = box.exec(*driver, *(["static"] if sessions_here else []), workdir="/repo", timeout=LIMIT)
                code = process.wait()  # first: a read held open for hours fails on a short network outage
                failure = process.stderr.read()[-2000:]
            try:
                row = json.loads(read(str(WORK / "result.json")))
            except Exception:  # no result file: the driver stopped before it wrote one
                row = None
            if sessions_here and row and "static" in row and "state" not in row:
                copy(str(PACKED), PACKED)
                box.terminate()  # the VM is paid by the second: the sessions need this machine alone
                box = None
                subprocess.run(["tar", "-C", "/", "-xzf", str(PACKED)], check=True)
                (WORK / "result.json").unlink(missing_ok=True)
                done = subprocess.run(["env", f"{HERE}=1", *driver[1:]], cwd="/repo", stdout=subprocess.DEVNULL,
                                      stderr=subprocess.PIPE, text=True, errors="replace")
                code, failure = done.returncode, done.stderr[-2000:]
                read, copy = (lambda path: Path(path).read_text(encoding="utf-8")), shutil.copy
                try:
                    row = json.loads(read(str(WORK / "result.json")))
                except Exception:
                    row = None
            for label in ("map", "review"):
                try:
                    copy(str(WORK / f"{label}.jsonl"), target / f"{label}.jsonl")
                except Exception:  # a session that never started has no stream
                    pass
            if row is None:
                raise SystemExit(f"exit {code}: {failure}")
            for path in filter(None, [row.get("final_report"), *(row.get("reports") or ())]):
                copy(path, target / Path(path).name)
        finally:
            if box:
                box.terminate()
            if scratch is not None:
                shutil.rmtree(scratch, ignore_errors=True)
        row["daodan"], row["sessions_here"] = daodan, sessions_here
        (target / "run.json").write_text(json.dumps(row, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({key: row.get(key) for key in ("state", "cause", "map_use", "tokens", "cost_usd", "seconds")}
                         | {"findings": len(row.get("findings") or ())}))
