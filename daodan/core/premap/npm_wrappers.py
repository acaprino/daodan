"""Static expansion of Wireit, npm-run-all / npm-run-all2, and Concurrently in `package.json` scripts.

Evaluated official CLIs (none run on the host per AGENTS.md):
- Wireit (`github.com/google/wireit`, `src/config.ts`, `src/analyzer.ts`): `wireit` executes the lifecycle script and
  exposes no `--dry-run`, `--list` or `--json` inspection command; its configuration is declarative JSON under
  `package.json#wireit`.
- npm-run-all / npm-run-all2 (`github.com/mysticatea/npm-run-all`, `github.com/bcomnes/npm-run-all2`,
  `bin/common/parse-cli-args.js`, `lib/match-tasks.js`): `npm-run-all`, `run-s` and `run-p` immediately spawn tasks and
  offer no dry-run listing flag; task patterns match `package.json#scripts` keys over `:`-delimited segments.
- Concurrently (`github.com/open-cli-tools/concurrently`, `src/bin/concurrently.ts`,
  `src/command-parser/expand-shortcut.ts`, `src/command-parser/expand-wildcard.ts`): `concurrently` and `conc`
  immediately spawn child processes with no dry-run flag; `<manager>:<script>` shorthands and `*` / `(!...)` wildcards
  expand against `package.json#scripts` keys.
"""
from __future__ import annotations

from collections.abc import Container, Iterable, Mapping, Sequence
from fnmatch import fnmatchcase
import posixpath

from daodan.core.premap import shell

DEPTH = 8
WRAPPERS = frozenset({"cross-env", "env", "c8", "nyc", "npx", "bunx"})

NPM_RUN_ALL_BINS = frozenset({"npm-run-all", "npm-run-all2", "run-s", "run-p"})
NPM_RUN_ALL_STOP = frozenset({"-h", "--help", "-v", "--version"})
NPM_RUN_ALL_SERIAL = frozenset({"-s", "--sequential", "--serial"})
NPM_RUN_ALL_PARALLEL = frozenset({"-p", "--parallel"})
NPM_RUN_ALL_VALUED = frozenset({"--max-parallel", "--npm-path", "-j", "--jobs"})
NPM_RUN_ALL_BOOL = frozenset({
    "-c", "--continue-on-error", "-l", "--print-label", "-n", "--print-name",
    "-r", "--race", "--silent", "--aggregate-output",
})
NPM_RUN_ALL_SHORT = frozenset({"c", "l", "n", "r", "s", "p"})

CONCURRENTLY_BINS = frozenset({"concurrently", "conc"})
CONCURRENTLY_MANAGERS = frozenset({"npm", "yarn", "pnpm", "bun"})
CONCURRENTLY_STOP = frozenset({"-h", "--help", "-v", "-V", "--version"})
CONCURRENTLY_BOOL = frozenset({
    "-k", "--kill-others", "--kill-others-on-fail", "-r", "--raw", "--no-color",
    "-g", "--group", "--timings", "-P", "--passthrough-arguments",
    "-i", "--handle-input", "--pad-prefix",
})
CONCURRENTLY_VALUED = frozenset({
    "-m", "--max-processes", "-n", "--names", "--name-separator",
    "-s", "--success", "-p", "--prefix", "-c", "--prefix-colors", "--prefix-color",
    "-l", "--prefix-length", "-t", "--timestamp-format",
    "--restart-tries", "--restart-after", "--default-input-target",
    "--kill-signal", "--kill-timeout", "--hide", "--cwd", "--teardown",
})
CONCURRENTLY_SHORT_BOOL = frozenset({"k", "r", "g", "i", "P"})
CONCURRENTLY_SHORT_VALUED = frozenset({"m", "n", "s", "p", "c", "l", "t"})

PM_WORKSPACE_FLAGS = frozenset({
    "-r", "--recursive", "--workspaces", "-ws", "-w", "--workspace",
    "--filter", "-F", "--prefix", "--cwd", "--dir", "-C",
})
PM_WORKSPACE_PREFIXES = (
    "--workspace=", "--workspaces=", "--filter=", "--prefix=", "--cwd=", "--dir=",
)
PM_VALUED_FLAGS = frozenset({"--loglevel", "--userconfig", "--globalconfig", "--cache"})


def _consume_pm_flags(tokens: list[str]) -> list[str] | None:
    """Strip local package-manager flags, returning `None` when workspace/recursive/directory flags target other packages."""
    rest = list(tokens)
    while rest and rest[0].startswith("-"):
        opt = rest[0]
        if opt == "--":
            return rest[1:]
        if (
            opt in PM_WORKSPACE_FLAGS
            or opt.startswith(PM_WORKSPACE_PREFIXES)
            or (opt.startswith(("-C", "-w", "-F")) and not opt.startswith("--") and len(opt) > 2)
        ):
            return None
        if "=" not in opt and opt in PM_VALUED_FLAGS:
            if len(rest) < 2:
                return None
            rest = rest[2:]
        else:
            rest = rest[1:]
    return rest


def unwrap_env(assigned: Mapping[str, str], words: Sequence[str]) -> tuple[dict[str, str], list[str]]:
    """Unwrap launcher wrappers (`cross-env`, `env`, `npx`, `bunx`, `c8`, `nyc`), preserving literal env assignments."""
    env = dict(assigned)
    argv = list(words)
    while argv and posixpath.basename(argv[0]) in WRAPPERS:
        wrapper, argv = posixpath.basename(argv[0]), argv[1:]
        if wrapper in ("cross-env", "env"):
            while argv:
                if wrapper == "env" and argv[0] in ("-i", "--ignore-environment"):
                    argv = argv[1:]
                elif wrapper == "env" and argv[0] in ("-u", "--unset") and len(argv) >= 2:
                    env.pop(argv[1], None)
                    argv = argv[2:]
                elif "=" in argv[0] and not argv[0].startswith("-"):
                    key, _, val = argv[0].partition("=")
                    if key:
                        env[key] = val
                    argv = argv[1:]
                else:
                    break
        elif wrapper in ("npx", "bunx"):
            while argv:
                if argv[0] in ("--no", "--yes", "--no-install", "-y", "-q", "--quiet", "--"):
                    argv = argv[1:]
                elif argv[0] in ("-p", "--package") and len(argv) >= 3:
                    argv = argv[2:]
                elif argv[0].startswith("--package=") and len(argv) >= 2:
                    argv = argv[1:]
                else:
                    break
    return env, argv


def unwrap_program(words: Sequence[str]) -> list[str]:
    """The executable and arguments after launcher wrappers, keeping shell tokens intact."""
    return unwrap_env({}, words)[1]


def dispatched(words: Sequence[str], scripts: Container[str]) -> tuple[str | None, list[str]]:
    """The local package script invoked by `words` (`npm run x`, `yarn x`, `pnpm x`, `bun run x`) and its arguments."""
    if not words:
        return None, []
    tool = posixpath.basename(words[0])
    if tool not in ("npm", "pnpm", "yarn", "bun"):
        return None, []
    rest = _consume_pm_flags(list(words[1:]))
    if not rest:
        return None, []
    if tool == "yarn" and rest[0] in ("workspace", "workspaces"):
        return None, []
    if rest[:1] in (["run"], ["run-script"]):
        rest = _consume_pm_flags(rest[1:])
        if not rest:
            return None, []
    elif tool != "bun" and rest and rest[0] in ("t", "tst", "test"):
        rest = ["test", *rest[1:]]
    elif tool != "bun" and rest[:1] == ["start"] and "start" in scripts:
        rest = ["start", *rest[1:]]
    elif tool not in ("yarn", "pnpm") or not rest or rest[0] not in scripts:
        return None, []
    if not rest or rest[0].startswith("-"):
        return None, []
    return rest[0], rest[2:] if rest[1:2] == ["--"] else rest[1:]


def wireit_invocation(words: Sequence[str]) -> list[str] | None:
    """If `words` invokes `wireit`, return any forwarded extra arguments, else `None`."""
    argv = unwrap_program(words)
    if not argv or posixpath.basename(argv[0]) != "wireit":
        return None
    extra = argv[1:]
    return extra[1:] if extra[:1] == ["--"] else extra


def parse_wireit_dependency(item: object) -> tuple[str, str | None] | None:
    """Parse one `wireit.<script>.dependencies` entry into `(dependency_label, local_script_or_None)`.

    Per Wireit's specification (`github.com/google/wireit`, `src/analyzer.ts`):
    - `"<name>"` (including colon-namespaced `"build:esm"`) or `":<name>"` names a script in the same `package.json`;
    - `"./dir:<name>"` or `"../dir:<name>"` names a script in another package directory;
    - `{"script": "...", "cascade": ...}` wraps any of the string forms above.
    """
    raw = item if isinstance(item, str) else item.get("script") if isinstance(item, Mapping) else None
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if not text:
        return None
    if text.startswith(":"):
        local = text[1:].strip()
        return (local, local) if local else None
    if text.startswith(("./", "../")):
        pkg_dir, sep, target = text.partition(":")
        target = target.strip()
        if not sep or not target:
            return None
        if posixpath.normpath(pkg_dir) == ".":
            return target, target
        return f"{pkg_dir}:{target}", None
    return text, text


def wireit_entry(wireit: Mapping[str, object] | None, name: str) -> dict | None:
    """Resolve `wireit[name]` into `{command, dependencies, local_dependencies, service}`, or `None`."""
    if not isinstance(wireit, Mapping):
        return None
    spec = wireit.get(name)
    if not isinstance(spec, Mapping):
        return None
    raw_cmd = spec.get("command")
    command = raw_cmd if isinstance(raw_cmd, str) and raw_cmd.strip() else None
    service = spec.get("service") is True or isinstance(spec.get("service"), Mapping)
    deps: list[str] = []
    local_deps: list[str] = []
    raw_deps = spec.get("dependencies")
    for item in raw_deps if isinstance(raw_deps, list) else ():
        parsed = parse_wireit_dependency(item)
        if parsed is not None:
            label, local = parsed
            if label not in deps:
                deps.append(label)
            if local is not None and local not in local_deps:
                local_deps.append(local)
    return {
        "command": command,
        "dependencies": deps,
        "local_dependencies": local_deps,
        "service": service,
    }


def _replace_in_word(word: str, rest: Sequence[str]) -> str:
    """Substitute `{1}`, `{2}`, `{@}`, `{*}`, `{N:-default}` and `{N:+alt}` argument placeholders."""
    out: list[str] = []
    i = 0
    while i < len(word):
        at = word.find("{", i)
        if at < 0:
            out.append(word[i:])
            break
        end = word.find("}", at + 1)
        if end < 0:
            out.append(word[i:])
            break
        out.append(word[i:at])
        inner = word[at + 1:end]
        replaced: str | None = None
        if inner in ("@", "*"):
            replaced = " ".join(rest)
        elif inner.isdigit() and int(inner) >= 1:
            idx = int(inner) - 1
            replaced = rest[idx] if idx < len(rest) else ""
        elif ":-" in inner:
            num, _, fallback = inner.partition(":-")
            if num.isdigit() and int(num) >= 1:
                idx = int(num) - 1
                val = rest[idx] if idx < len(rest) else ""
                replaced = val if val else fallback
        elif ":+" in inner:
            num, _, alt = inner.partition(":+")
            if num.isdigit() and int(num) >= 1:
                idx = int(num) - 1
                val = rest[idx] if idx < len(rest) else ""
                replaced = alt if val else ""
        out.append(word[at:end + 1] if replaced is None else replaced)
        i = end + 1
    return "".join(out)


def _substitute_placeholders(tokens: Sequence[str], rest: Sequence[str]) -> list[str]:
    out: list[str] = []
    for token in tokens:
        if token == "{@}":
            out.extend(rest)
        elif "{" in token and "}" in token:
            replaced = _replace_in_word(token, rest)
            if replaced or not (token.startswith("{") and token.endswith("}")):
                out.append(replaced)
        else:
            out.append(token)
    return out


def _split_tail_args(tail: str) -> list[str]:
    tail = tail.strip()
    if not tail:
        return []
    try:
        return shell.argv(f"_ {tail}")[1:]
    except ValueError:
        return tail.split()


def _split_pattern_and_args(raw: str, rest: Sequence[str]) -> tuple[str, list[str]] | None:
    stripped = raw.strip()
    if not stripped:
        return None
    if not any(ch.isspace() for ch in stripped):
        tokens = [stripped]
    else:
        try:
            tokens = shell.argv(stripped)
        except ValueError:
            idx = next(i for i, ch in enumerate(stripped) if ch.isspace())
            tokens = [stripped[:idx], *_split_tail_args(stripped[idx:])]
    substituted = _substitute_placeholders(tokens, rest)
    if not substituted:
        return None
    pattern, extra = substituted[0], substituted[1:]
    if extra[:1] == ["--"]:
        extra = extra[1:]
    return pattern, extra


def _expand_braces(pattern: str) -> list[str]:
    open_at = pattern.find("{")
    close_at = pattern.find("}", open_at + 1) if open_at >= 0 else -1
    if open_at < 0 or close_at < 0 or "," not in pattern[open_at + 1:close_at]:
        return [pattern]
    prefix, suffix = pattern[:open_at], pattern[close_at + 1:]
    return [
        out
        for part in pattern[open_at + 1:close_at].split(",")
        for out in _expand_braces(f"{prefix}{part}{suffix}")
    ]


def match_npm_run_all(pattern: str, scripts: Iterable[str]) -> list[str]:
    """Match a task pattern against `scripts` per npm-run-all (`lib/match-tasks.js`).

    `npm-run-all` swaps `:` and `/` before calling `minimatch`, so `*` and `?` match only within a single
    `:`-delimited segment (`compile:*` matches `compile:esm` and not `compile:css:min`), while `**` matches across
    `:` segments (`compile:**` matches one or more trailing segments after `compile:`, never `compile` itself).
    """
    names = list(scripts)
    name_set = set(names)
    matched: list[str] = []
    for sub in _expand_braces(pattern):
        if not any(ch in sub for ch in ("*", "?", "[")):
            if sub in name_set and sub not in matched:
                matched.append(sub)
            continue
        raw_parts = sub.split(":")
        pat_parts = tuple(
            part for idx, part in enumerate(raw_parts)
            if part != "**" or idx == 0 or raw_parts[idx - 1] != "**"
        )
        for candidate in names:
            if candidate in matched:
                continue
            cand_parts = tuple(candidate.split(":"))
            memo: dict[tuple[int, int], bool] = {}

            def _walk(pi: int, ci: int) -> bool:
                state = (pi, ci)
                if state in memo:
                    return memo[state]
                if pi == len(pat_parts):
                    res = ci == len(cand_parts)
                elif pat_parts[pi] == "**":
                    min_take = 1 if (pi == len(pat_parts) - 1 and pi > 0) else 0
                    res = any(_walk(pi + 1, next_ci) for next_ci in range(ci + min_take, len(cand_parts) + 1))
                elif ci < len(cand_parts) and fnmatchcase(cand_parts[ci], pat_parts[pi]):
                    res = _walk(pi + 1, ci + 1)
                else:
                    res = False
                memo[state] = res
                return res

            if _walk(0, 0):
                matched.append(candidate)
    return matched


def parse_npm_run_all(words: Sequence[str], scripts: Iterable[str]) -> list[dict] | None:
    """Parse an `npm-run-all` / `npm-run-all2` / `run-s` / `run-p` command into ordered serial/parallel groups.

    Returns `None` when `words` does not invoke npm-run-all, or a list of `{"parallel": bool, "tasks": [(name, args)]}`.
    """
    argv = unwrap_program(words)
    if not argv:
        return None
    program = posixpath.basename(argv[0])
    if program not in NPM_RUN_ALL_BINS:
        return None

    raw_groups: list[tuple[bool, list[str]]] = [(program == "run-p", [])]
    rest: list[str] = []

    def _switch(parallel: bool) -> None:
        if not raw_groups[-1][1]:
            raw_groups[-1] = (parallel, raw_groups[-1][1])
        else:
            raw_groups.append((parallel, []))

    i = 1
    while i < len(argv):
        token = argv[i]
        if token == "--":
            rest = argv[i + 1:]
            break
        if token in NPM_RUN_ALL_STOP:
            return []
        if token in NPM_RUN_ALL_SERIAL:
            _switch(False)
            i += 1
            continue
        if token in NPM_RUN_ALL_PARALLEL:
            _switch(True)
            i += 1
            continue
        if token in NPM_RUN_ALL_VALUED:
            i += 2
            continue
        if any(token.startswith(f"{flag}=") for flag in NPM_RUN_ALL_VALUED):
            i += 1
            continue
        if token in NPM_RUN_ALL_BOOL:
            i += 1
            continue
        if token.startswith("-") and not token.startswith("--") and len(token) > 1:
            cluster = token[1:]
            if "h" in cluster or "v" in cluster:
                return []
            if all(ch in NPM_RUN_ALL_SHORT for ch in cluster):
                for ch in cluster:
                    if ch == "p":
                        _switch(True)
                    elif ch == "s":
                        _switch(False)
                i += 1
                continue
        if token.startswith("-"):
            i += 1
            continue
        raw_groups[-1][1].append(token)
        i += 1

    script_list = list(scripts)
    groups: list[dict] = []
    for parallel, patterns in raw_groups:
        tasks: list[tuple[str, list[str]]] = []
        for raw in patterns:
            parsed = _split_pattern_and_args(raw, rest)
            if parsed is None:
                continue
            pattern, extra = parsed
            for matched in match_npm_run_all(pattern, script_list):
                tasks.append((matched, list(extra)))
        if tasks:
            groups.append({"parallel": parallel, "tasks": tasks})
    return groups


def match_concurrently_wildcard(pattern: str, scripts: Iterable[str]) -> list[str]:
    """Expand a Concurrently `<manager>:<pattern>` wildcard against `scripts` (`expand-wildcard.ts`).

    Concurrently's `*` matches across `:` as well as `-`, and `(!a|b)` excludes matching script suffixes or names.
    """
    exclusions: list[tuple[str | None, list[str]]] = []
    cleaned: list[str] = []
    i = 0
    while i < len(pattern):
        at = pattern.find("(!", i)
        if at < 0:
            cleaned.append(pattern[i:])
            break
        end = pattern.find(")", at + 2)
        if end < 0:
            cleaned.append(pattern[i:])
            break
        cleaned.append(pattern[i:at])
        prefix_so_far = "".join(cleaned)
        star_prefix = prefix_so_far[:-1] if prefix_so_far.endswith("*") and "*" not in prefix_so_far[:-1] else None
        parts = [part for part in pattern[at + 2:end].split("|") if part]
        if parts:
            exclusions.append((star_prefix, parts))
        i = end + 1
    base_glob = "".join(cleaned)

    matched: list[str] = []
    for name in scripts:
        if not fnmatchcase(name, base_glob):
            continue
        omitted = False
        for star_prefix, parts in exclusions:
            for ex in parts:
                if fnmatchcase(name, ex):
                    omitted = True
                    break
                if star_prefix is not None and name.startswith(star_prefix):
                    tail = name[len(star_prefix):]
                    if fnmatchcase(tail, ex) or (not any(ch in ex for ch in ("*", "?", "[")) and tail.startswith(ex)):
                        omitted = True
                        break
            if omitted:
                break
        if not omitted and name not in matched:
            matched.append(name)
    return matched


def parse_concurrently(words: Sequence[str], scripts: Iterable[str]) -> list[dict] | None:
    """Parse a `concurrently` / `conc` invocation into concurrent items.

    Returns `None` when `words` does not invoke Concurrently, or a list of items:
    - `{"kind": "script", "script": str, "args": list[str], "manager": str}` for `<npm|yarn|pnpm|bun>:<pattern>`
    - `{"kind": "command", "command": str}` for shell command arguments.
    """
    argv = unwrap_program(words)
    if not argv or posixpath.basename(argv[0]) not in CONCURRENTLY_BINS:
        return None

    raw_items: list[str] = []
    passthrough = False
    rest: list[str] = []
    i = 1
    while i < len(argv):
        token = argv[i]
        if token == "--":
            if passthrough or raw_items:
                rest = argv[i + 1:]
            else:
                raw_items.extend(argv[i + 1:])
            break
        if token in CONCURRENTLY_STOP:
            return []
        if token in ("-P", "--passthrough-arguments") or token in ("--passthrough-arguments=true", "-P=true"):
            passthrough = True
            i += 1
            continue
        if token in CONCURRENTLY_VALUED:
            i += 2
            continue
        if any(token.startswith(f"{flag}=") for flag in (*CONCURRENTLY_VALUED, *CONCURRENTLY_BOOL)):
            i += 1
            continue
        if token in CONCURRENTLY_BOOL:
            i += 1
            continue
        if token.startswith("-") and not token.startswith("--") and len(token) > 1:
            cluster = token[1:]
            if any(ch in ("h", "v", "V") for ch in cluster):
                return []
            if "=" in cluster:
                if cluster.startswith("P=true"):
                    passthrough = True
                i += 1
                continue
            if cluster[0] in CONCURRENTLY_SHORT_VALUED:
                # `-m2` carries its value inline; `-m 2` consumes the next token.
                i += 1 if len(cluster) > 1 else 2
                continue
            if all(ch in CONCURRENTLY_SHORT_BOOL for ch in cluster):
                if "P" in cluster:
                    passthrough = True
                i += 1
                continue
            if all(ch in CONCURRENTLY_SHORT_BOOL for ch in cluster[:-1]) and cluster[-1] in CONCURRENTLY_SHORT_VALUED:
                if "P" in cluster[:-1]:
                    passthrough = True
                i += 2
                continue
        if token.startswith("-"):
            i += 1
            continue
        raw_items.append(token)
        i += 1

    script_list = list(scripts)
    script_set = set(script_list)
    items: list[dict] = []
    for raw in raw_items:
        text = _replace_in_word(raw, rest).strip() if (passthrough and "{" in raw) else raw.strip()
        if not text:
            continue
        pm, sep, after = text.partition(":")
        if sep and pm in CONCURRENTLY_MANAGERS and after and not after[0].isspace():
            ws = next((idx for idx, ch in enumerate(after) if ch.isspace()), -1)
            pattern = after if ws < 0 else after[:ws]
            extra = [] if ws < 0 else _split_tail_args(after[ws:])
            if extra[:1] == ["--"]:
                extra = extra[1:]
            if "*" in pattern:
                for matched in match_concurrently_wildcard(pattern, script_list):
                    items.append({"kind": "script", "script": matched, "args": list(extra), "manager": pm})
            elif pattern in script_set:
                items.append({"kind": "script", "script": pattern, "args": list(extra), "manager": pm})
        else:
            items.append({"kind": "command", "command": text})
    return items


def wrapper_needs(
    script_name: str,
    script_body: str,
    scripts: Mapping[str, str],
) -> list[str]:
    """Ordered local script names invoked through `npm-run-all`/`run-s`/`run-p` or `concurrently` in `script_body`."""
    needs: list[str] = []
    for _, words in shell.commands(script_body) or ():
        if (groups := parse_npm_run_all(words, scripts)) is not None:
            needs.extend(target for group in groups for target, _ in group["tasks"] if target != script_name)
        elif (items := parse_concurrently(words, scripts)) is not None:
            for item in items:
                if item["kind"] == "script":
                    if item["script"] != script_name:
                        needs.append(item["script"])
                else:
                    for _, sub_words in shell.commands(item["command"]) or ():
                        sub_argv = unwrap_program(sub_words)
                        if not sub_argv:
                            continue
                        sub_target, _ = dispatched(sub_argv, scripts)
                        if sub_target and sub_target in scripts and sub_target != script_name:
                            needs.append(sub_target)
                        elif (sub_groups := parse_npm_run_all(sub_argv, scripts)) is not None:
                            needs.extend(t for g in sub_groups for t, _ in g["tasks"] if t != script_name)
    return list(dict.fromkeys(needs))
