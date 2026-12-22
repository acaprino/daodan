"""PreToolUse mechanical guard for senior-review runs: blocks secrets (via Daodan's secret check + file-formats) and out-of-root writes.

Active only during a review — when an active `.team-review/guard.json` (or `DAODAN_REVIEW_GUARD`) exists,
or when invoked by `senior-review:isolated-worker` or `senior-review:isolated-worker-map`. Outside a review it exits 0 without touching anything.

Secret detection is `secret_mask` (Daodan's engine with Secretlint's and the catalogues' rules) alone: no file is forbidden for its name (the owner's rule of
10 December 2026, `daodan.secrets`). At `write`, the target tree is walked under Daodan's `Perimeter` and scanned in
with the secret check so the files it flags are blocked before `Read` or `Grep` opens them; unscanned or modified files are checked live on `Read` (fail-closed).

Commands:
    daodan review_guard --hook
    daodan review_guard write --out GUARD.json --root TARGET_ROOT --writable DIR [--forbid PATH ...] [--forbid-glob PAT ...]
    daodan review_guard close --guard GUARD.json
"""
from __future__ import annotations

import argparse
import fnmatch
import functools
import json
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath

from daodan.core import confinement, secret_mask, source_files, tree_scope
from daodan.core.container import Gap

SCHEMA = "daodan/review-guard/v1"
READ_TOOLS = frozenset({"Read"})
WRITE_TOOLS = frozenset({"Write", "Edit", "NotebookEdit"})
SEARCH_TOOLS = frozenset({"Grep", "Glob"})
# Ripgrep built-in type names whose extensions are unambiguously distinct from secret configs.
TYPE_SUFFIXES = {
    "py": {".py", ".pyi"},
    "python": {".py", ".pyi"},
    "java": {".java"},
    "js": {".js", ".jsx", ".mjs", ".cjs"},
    "ts": {".ts", ".tsx", ".mts", ".cts"},
    "rust": {".rs"},
    "go": {".go"},
    "md": {".md", ".markdown"},
    "css": {".css", ".scss", ".less"},
    "html": {".html", ".htm"},
    "sql": {".sql"},
    "tf": {".tf", ".tfvars"},
}
_PACKAGE_DIR = Path(__file__).resolve().parents[1]
_DAODAN_SAFE_ROOTS = tuple(
    p.resolve() for p in (_PACKAGE_DIR / "review", _PACKAGE_DIR.parent / "plugins" / "senior-review")
    if p.exists()
)


def _norm(path: Path) -> Path:
    return Path(os.path.normcase(os.path.normpath(str(path))))


def _is_under(path: Path, parent: Path) -> bool:
    try:
        _norm(path).relative_to(_norm(parent))
        return True
    except ValueError:
        return False


def _same_path(first: Path, second: Path) -> bool:
    return _norm(first) == _norm(second)


def _abs(raw: str | Path, base: Path) -> Path:
    candidate = Path(raw)
    return candidate if candidate.is_absolute() else base / candidate


def _candidates(raw: str | Path, base: Path) -> list[Path]:
    """Both the normalized logical path and resolved symlink target, so symlinks cannot bypass bans."""
    logical = _abs(raw, base)
    resolved = logical.resolve(strict=False)
    return [logical] if _same_path(logical, resolved) else [logical, resolved]


def _expand_braces(token: str) -> list[str]:
    """Expand single-level `{a,b}` brace globs, preserving a leading `!` negation prefix."""
    neg = "!" if token.startswith("!") else ""
    body = token[1:] if neg else token
    start = body.find("{")
    end = body.find("}", start + 1) if start != -1 else -1
    if start == -1 or end == -1:
        return [token]
    prefix, inner, suffix = body[:start], body[start + 1:end], body[end + 1:]
    expanded = []
    for choice in inner.split(","):
        expanded.extend(_expand_braces(neg + prefix + choice + suffix))
    return expanded


def _strip_rel_prefix(value: str) -> str:
    while value.startswith("./"):
        value = value[2:]
    return value.lstrip("/")


def _match_glob(rel_posix: str, pattern: str) -> bool:
    """Match a POSIX relative path against a ripgrep-style glob, supporting `**` on Python 3.12+."""
    rel = _strip_rel_prefix(rel_posix)
    pat = _strip_rel_prefix(pattern)
    if not pat:
        return False
    if os.name == "nt":
        rel, pat = rel.lower(), pat.lower()
    if "/" not in pat:
        return fnmatch.fnmatchcase(PurePosixPath(rel).name, pat)
    parts_r = rel.split("/")
    parts_p = pat.split("/")

    @functools.lru_cache(maxsize=None)
    def dp(i: int, j: int) -> bool:
        if j == len(parts_p):
            return i == len(parts_r)
        if parts_p[j] == "**":
            return dp(i, j + 1) or (i < len(parts_r) and dp(i + 1, j))
        if i < len(parts_r) and fnmatch.fnmatchcase(parts_r[i], parts_p[j]):
            return dp(i + 1, j + 1)
        return False

    return dp(0, 0)


def _grep_excludes(rel_posix: str, glob_str: str | None, file_type: str | None) -> bool:
    """Whether a Grep call's `type` or `glob` excludes `rel_posix` from being opened."""
    if isinstance(file_type, str) and file_type.lower() in TYPE_SUFFIXES:
        if PurePosixPath(rel_posix).suffix.lower() not in TYPE_SUFFIXES[file_type.lower()]:
            return True
    if not isinstance(glob_str, str) or not glob_str.strip():
        return False
    positives: list[str] = []
    negatives: list[str] = []
    for raw_token in glob_str.split():
        for token in _expand_braces(raw_token):
            if token.startswith("!"):
                negatives.append(token[1:])
            else:
                positives.append(token)
    if any(_match_glob(rel_posix, pat) for pat in negatives):
        return True
    if positives and not any(_match_glob(rel_posix, pat) for pat in positives):
        return True
    return False


def _is_isolated_worker(event: dict) -> bool:
    for key in ("agent_type", "subagent_type", "agent_name", "role"):
        value = event.get(key)
        if isinstance(value, str) and value.rpartition(":")[2] in ("isolated-worker", "isolated-worker-map"):
            return True
    return False


def find_guard_file(cwd: Path, env: dict | None = None) -> Path | None:
    """Locate an explicit or workspace `.team-review/guard.json` without creating anything."""
    env_map = os.environ if env is None else env
    explicit = env_map.get("DAODAN_REVIEW_GUARD")
    if explicit:
        return Path(explicit)
    roots = [cwd]
    project_dir = env_map.get("CLAUDE_PROJECT_DIR")
    if project_dir:
        roots.append(Path(project_dir))
    seen: set[Path] = set()
    for start in roots:
        for folder in (start, *start.parents):
            norm_folder = _norm(folder)
            if norm_folder in seen:
                continue
            seen.add(norm_folder)
            candidate = folder / ".team-review" / "guard.json"
            if candidate.exists() or candidate.is_symlink():
                return candidate
    return None


def _load_policy(guard_file: Path) -> tuple[dict | None, str | None]:
    try:
        confinement.reject_link(guard_file)
        data = json.loads(guard_file.read_text(encoding="utf-8"))
    except (OSError, ValueError, confinement.ConfinementError) as error:
        return None, f"Blocked by review guard: unreadable or unsafe policy {guard_file}: {error}"
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        return None, f"Blocked by review guard: invalid policy schema in {guard_file}"
    return data, None


def _rel_under(path: Path, root: Path) -> str | None:
    """POSIX relative path preserving original case when `path` is under `root`, else None."""
    for cand in (path, path.resolve(strict=False)):
        for base in (root, root.resolve(strict=False)):
            if _is_under(cand, base):
                try:
                    return cand.relative_to(base).as_posix()
                except ValueError:
                    return _norm(cand).relative_to(_norm(base)).as_posix()
    return None


def _rel_key(rel: str) -> str:
    return rel.lower() if os.name == "nt" else rel


def _forbidden_match(target: Path, root: Path, forbidden_paths: list[Path], forbidden_globs: list[str]) -> str | None:
    for candidate in (target, target.resolve(strict=False)):
        for banned in forbidden_paths:
            if _same_path(candidate, banned) or _same_path(candidate, banned.resolve(strict=False)):
                return f"forbidden path {banned.name!r}"
        rel_posix = _rel_under(candidate, root) or candidate.as_posix()
        for pat in forbidden_globs:
            if _match_glob(rel_posix, pat):
                return f"forbidden pattern {pat!r}"
    return None


OVERSIZED = "exceeds"  # the head of the skip reason of a file above MAX_PARSE_BYTES: never checked, so forbidden
BOMS = (b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")  # UTF-16 and UTF-32: ripgrep transcodes them
LIVE_CHECKS = 500  # files a Grep may reach that the review's start did not check: above it, the Grep must be narrowed


def _searchable(path: Path) -> bool:
    """Whether a Grep would print lines of `path`: ripgrep skips a file with a NUL byte unless a BOM says UTF-16 or
    UTF-32 (its `--binary` default for files it finds), so a binary file above the check's size limit stays allowed."""
    try:
        with path.open("rb") as handle:
            head = handle.read(8192)
    except OSError:
        return True
    return b"\x00" not in head or head.startswith(BOMS)


def _grep_reads(target: Path) -> list[Path]:
    """The files a Grep on `target` reads. Claude Code's Grep is ripgrep with `--hidden`: hidden files and an explicit
    path that Git ignores are read too, which Daodan's Perimeter leaves out. Listed by ripgrep itself; without it, every
    file under `target` but `.git`, a superset."""
    rg = tree_scope.program("rg")
    if rg is not None:
        try:
            done = subprocess.run([rg, "--files", "--hidden", "--no-config", "--no-messages", "--null", "--", str(target)],
                                  capture_output=True, timeout=60)
            if done.returncode in (0, 1):
                return [Path(os.fsdecode(raw)) for raw in done.stdout.split(b"\0") if raw]
        except (OSError, subprocess.SubprocessError):
            pass
    if target.is_file():
        return [target]
    found = []
    for directory, dirs, files in os.walk(target):
        dirs[:] = [name for name in dirs if name != ".git"]
        found.extend(Path(directory) / name for name in files)
    return found


def _read_text_for_scan(path: Path) -> tuple[str | None, str | None]:
    """Read a regular file up to MAX_PARSE_BYTES, binary ones too (`_scan_read_live`); returns `(text, skip_or_error)`."""
    try:
        confinement.reject_link(path)
        st = path.stat()
    except (OSError, confinement.ConfinementError) as error:
        return None, f"unreadable ({error})"
    if not path.is_file():
        return None, "not-a-file"
    if st.st_size > source_files.MAX_PARSE_BYTES:
        return None, (f"{OVERSIZED} {source_files.MAX_PARSE_BYTES} bytes" if _searchable(path)
                      else f"binary above {source_files.MAX_PARSE_BYTES} bytes")
    try:
        data = path.read_bytes()
    except OSError as error:
        return None, f"unreadable ({error})"
    if secret_mask.key_store(data):
        return None, secret_mask.KEY_STORE
    return data.decode("utf-8", errors="replace"), None


def _is_verified_clean(target: Path, base_root: Path, writable_roots: list[Path], policy: dict | None) -> bool:
    """True when `target` is safe to skip the live secret check (trusted review artifact/role or Phase 0 verified)."""
    resolved = target.resolve(strict=False)
    # Symlinks are never trusted by path alone.
    if target.is_symlink():
        return False
    # Review artifacts written by the pipeline itself inside `writable_roots`.
    if writable_roots and any(_is_under(target, w) and _is_under(resolved, w.resolve(strict=False)) for w in writable_roots):
        return True
    # Daodan's own packaged role/plugin markdown files when reviewing an external project.
    if not _is_under(resolved, base_root.resolve(strict=False)):
        if any(_is_under(resolved, safe) for safe in _DAODAN_SAFE_ROOTS):
            return True
    if not policy or (policy.get("secretlint") or {}).get("status") != "scanned":
        return False
    scanned_files = policy.get("scanned_files")
    if not isinstance(scanned_files, dict):
        return False
    rel = _rel_under(target, base_root)
    if rel is None:
        return False
    recorded = scanned_files.get(rel)
    if recorded is None and os.name == "nt":
        wanted = _rel_key(rel)
        recorded = next((v for k, v in scanned_files.items() if _rel_key(k) == wanted), None)
    if not (isinstance(recorded, list) and len(recorded) == 2):
        return False
    try:
        st = target.stat()
    except OSError:
        return False
    return [st.st_mtime_ns, st.st_size] == recorded


def _scan_read_live(raw_path: str, target: Path) -> str | None:
    """Run the secret check live on a single file before `Read`; fail-closed if it finds a secret or is unavailable."""
    resolved = target.resolve(strict=False)
    if not resolved.exists() or not resolved.is_file():
        return None
    try:
        st = resolved.stat()
    except OSError:
        return None
    if st.st_size > source_files.MAX_PARSE_BYTES:
        return (
            f"Blocked Read on {raw_path!r}: file exceeds the secret check's size limit "
            f"({source_files.MAX_PARSE_BYTES} bytes) and was not verified at review start."
        )
    try:
        data = resolved.read_bytes()
    except OSError as error:
        return f"Blocked Read on {raw_path!r}: unable to verify it for secrets ({error})."
    if secret_mask.key_store(data):
        return (f"Blocked Read on {raw_path!r}: a PKCS#12 key store [{secret_mask.KEY_STORE}] is withheld whole, as the "
                "secret check cannot read what it encrypts.")
    # A NUL byte is no reason to skip the check: UTF-16 text has one beside each ASCII character, and a binary can hold
    # a secret in text among its bytes. `secret_mask` reads through both.
    text = data.decode("utf-8", errors="replace")
    try:  # under the file's name and the one it is read by (a link): a rule can read a file for its name
        checked = secret_mask.masked(text, resolved.as_posix(), target.as_posix())
    except Gap as error:
        return f"Blocked Read on {raw_path!r}: {secret_mask.UNAVAILABLE} ({error})"
    if checked["found"]:
        kinds = ", ".join(checked["kinds"])
        return f"Blocked Read on {raw_path!r}: the secret check found secret(s) [{kinds}]."
    return None


def evaluate(event: dict, *, env: dict | None = None) -> str | None:
    """Return a denial reason if `event` violates active review guard rules, else None to allow."""
    if not isinstance(event, dict):
        return None
    tool = event.get("tool_name")
    tool_input = event.get("tool_input")
    if not isinstance(tool, str) or not isinstance(tool_input, dict):
        return None
    if tool not in READ_TOOLS and tool not in WRITE_TOOLS and tool not in SEARCH_TOOLS:
        return None

    cwd = Path(event.get("cwd") or os.getcwd())
    worker = _is_isolated_worker(event)
    guard_file = find_guard_file(cwd, env)

    policy: dict | None = None
    if guard_file is not None and (guard_file.exists() or guard_file.is_symlink()):
        policy, err = _load_policy(guard_file)
        if err:
            return err
        if not policy.get("active"):
            policy = None

    if policy is None and not worker:
        return None

    base_root = _abs(policy["root"], guard_file.parent.parent) if policy and policy.get("root") else cwd
    forbidden_paths = [_abs(p, base_root) for p in (policy.get("forbidden_paths") or [])] if policy else []
    forbidden_globs = [str(g) for g in (policy.get("forbidden_globs") or [])] if policy else []

    if policy and policy.get("writable_roots") is not None:
        writable_roots = [_abs(w, guard_file.parent.parent) for w in policy["writable_roots"]]
    elif worker:
        writable_roots = [cwd / ".team-review", cwd / ".daodan"]
    else:
        writable_roots = []

    if tool in READ_TOOLS or tool in WRITE_TOOLS:
        raw_path = tool_input.get("file_path") or tool_input.get("notebook_path")
        if not isinstance(raw_path, str) or not raw_path.strip():
            return None
        target = _abs(raw_path, cwd)
        if tool in WRITE_TOOLS and guard_file is not None and _same_path(target, guard_file):
            return "Blocked Write: review guard policy file cannot be modified during a review."
        hit = _forbidden_match(target, base_root, forbidden_paths, forbidden_globs)
        if hit:
            return f"Blocked {tool} on {raw_path!r}: matches {hit}."
        if tool in WRITE_TOOLS and writable_roots and not (policy and policy.get("allow_writes")):
            if not any(all(_is_under(cand, wroot) for cand in _candidates(raw_path, cwd)) for wroot in writable_roots):
                allowed = ", ".join(str(w) for w in writable_roots)
                return f"Blocked {tool} on {raw_path!r}: outside allowed review output root(s) [{allowed}]."
        if tool in READ_TOOLS and not _is_verified_clean(target, base_root, writable_roots, policy):
            return _scan_read_live(raw_path, target)
        return None

    # Search tools (`Grep`, `Glob`)
    raw_dir = tool_input.get("path")
    search_target = _abs(raw_dir, cwd) if isinstance(raw_dir, str) and raw_dir.strip() else cwd
    hit = _forbidden_match(search_target, base_root, forbidden_paths, forbidden_globs)
    if hit:
        return f"Blocked {tool} on {raw_dir or str(cwd)!r}: matches {hit}."

    if tool == "Grep":
        # Disallow grepping unrelated directories outside the reviewed target and writable roots.
        allowed_bases = [base_root, *writable_roots]
        resolved_search = search_target.resolve(strict=False)
        in_scope = any(
            _is_under(resolved_search, b.resolve(strict=False)) or _is_under(b.resolve(strict=False), resolved_search)
            for b in allowed_bases
        )
        if not in_scope:
            return (
                f"Blocked Grep on {raw_dir or str(cwd)!r}: outside reviewed target root {base_root.as_posix()!r}."
            )
        if policy and (policy.get("secretlint") or {}).get("status") == "gap":
            return (
                f"Blocked Grep on {raw_dir or str(cwd)!r}: the secret check did not complete at review start "
                f"({policy['secretlint'].get('error', 'unavailable')}). Resolve it and re-run review_guard write."
            )
        if policy is None:  # an isolated worker with no scan of the review's start: the scan is now, of what it searches
            flagged, _, summary = scan_target(search_target)
            if summary["status"] == "gap":
                return (f"Blocked Grep on {raw_dir or str(cwd)!r}: the secret check did not scan it "
                        f"({summary.get('error', 'unavailable')}).")
            scanned_base = search_target.parent if search_target.is_file() else search_target
            forbidden_paths = [_abs(rel, scanned_base.resolve()) for rel in flagged]
        exposed: list[str] = []
        glob_str = tool_input.get("glob")
        file_type = tool_input.get("type")
        for banned in forbidden_paths:
            rel = _rel_under(banned, search_target)
            if rel is not None and not _grep_excludes(rel, glob_str, file_type):
                exposed.append(rel)
        banned_keys = {_norm(path) for path in forbidden_paths}
        live = [path for path in _grep_reads(search_target) if _norm(path) not in banned_keys
                and not _grep_excludes(_rel_under(path, search_target) or path.name, glob_str, file_type)
                and not _is_verified_clean(path, base_root, writable_roots, policy) and _searchable(path)]
        if len(live) > LIVE_CHECKS:
            return (f"Blocked Grep on {raw_dir or str(cwd)!r}: it reaches {len(live)} files the secret check did not "
                    f"verify at review start. Narrow the path or the glob.")
        for path in live:
            if _scan_read_live(str(path), path) is not None:
                exposed.append(_rel_under(path, search_target) or path.name)
        if exposed:
            sample = ", ".join(exposed[:5])
            hint = f"!{PurePosixPath(exposed[0]).name}" if "/" not in exposed[0] else f"!**/{PurePosixPath(exposed[0]).name}"
            return (
                f"Blocked Grep on {raw_dir or str(cwd)!r}: directory contains forbidden file(s) [{sample}]. "
                f"Exclude them with glob {hint!r} or narrow path to a subdirectory without forbidden files."
            )
    return None


def scan_target(root: Path, *, skip_rels: set[str] | None = None) -> tuple[list[str], dict[str, list[int]], dict]:
    """Walk `root` under Daodan's Perimeter and check its files for secrets: the files it flags are forbidden, and so
    are those too large for the check (`Read` refuses them; `Grep` would open them unchecked). A PKCS#12 key store
    (`secret_mask.key_store`) is a finding and no known clean file, so the live check refuses it to `Read`. It is not
    forbidden: a `Grep` prints no line of a binary, and a forbidden file would stop every one of the folders above it.

    Returns `(forbidden_rel_paths, scanned_files_stat_map, secretlint_summary)`.
    Never opens explicitly forbidden files (`skip_rels`) and never includes secret contents in any returned structure.
    """
    resolved_root = Path(root).resolve()
    skip_keys = {_rel_key(r) for r in (skip_rels or ())}
    text_items: list[tuple[str, str]] = []
    stat_map: dict[str, list[int]] = {}
    stores: list[str] = []
    unchecked: list[str] = []
    rel_base = resolved_root.parent if resolved_root.is_file() else resolved_root

    if resolved_root.exists():
        walked = list(source_files.iter_walked(resolved_root))
        seen = set(walked)
        # A Grep reads hidden files and an ignored path named outright: checked now, so they are no live check later.
        walked += [path for path in _grep_reads(resolved_root) if path not in seen and path.is_file()]
        for path in walked:
            rel = _rel_under(path, rel_base)
            if rel is None:
                continue
            if _rel_key(rel) in skip_keys:
                continue
            text, skip = _read_text_for_scan(path)
            if skip is not None and skip.startswith(OVERSIZED):
                unchecked.append(rel)
            if skip == secret_mask.KEY_STORE:
                stores.append(rel)
            if skip is not None or text is None:
                continue
            try:
                st = path.stat()
            except OSError:
                continue
            text_items.append((rel, text))
            stat_map[rel] = [st.st_mtime_ns, st.st_size]

    try:
        hits = {**secret_mask.scan_texts(text_items), **{rel: [secret_mask.KEY_STORE] for rel in stores}}
    except Gap as error:
        summary = {"status": "gap", "error": str(error), "remedy": error.remedy, "scanned_files": 0, "flagged_files": 0}
        return [], {}, summary

    for rel in hits:
        stat_map.pop(rel, None)
    summary = {
        "status": "scanned",
        "scanned_files": len(stat_map),
        "flagged_files": len(hits),
        "unchecked_files": len(unchecked),
        "findings": [{"path": rel, "kinds": kinds} for rel, kinds in sorted(hits.items())],
    }
    return [*(rel for rel in hits if rel not in stores), *unchecked], stat_map, summary


def write_policy(out: Path, root: Path, writable: list[Path],
                 forbidden_paths: list[str] | None = None,
                 forbidden_globs: list[str] | None = None) -> dict:
    resolved_root = Path(root).resolve()
    rel_base = resolved_root.parent if resolved_root.is_file() else resolved_root
    explicit: list[str] = []
    for raw in (forbidden_paths or []):
        candidate = _abs(raw, rel_base)
        rel = _rel_under(candidate, rel_base)
        explicit.append(rel if rel is not None else raw.replace("\\", "/"))
    scanned_forbidden, scanned_files, secretlint_summary = scan_target(resolved_root, skip_rels=set(explicit))
    merged_forbidden = list(dict.fromkeys([*explicit, *scanned_forbidden]))
    payload = {
        "schema": SCHEMA,
        "active": True,
        "root": rel_base.as_posix(),
        "writable_roots": [Path(item).resolve().as_posix() for item in writable],
        "forbidden_paths": merged_forbidden,
        "forbidden_globs": list(dict.fromkeys(forbidden_globs or [])),
        "secretlint": secretlint_summary,
        "scanned_files": scanned_files,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    confinement.reject_link(out)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
    return payload


def close_policy(guard_file: Path) -> None:
    if not guard_file.exists():
        return
    confinement.reject_link(guard_file)
    data = json.loads(guard_file.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data["active"] = False
        guard_file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--hook", action="store_true", help="evaluate a PreToolUse hook event from stdin")
    sub = parser.add_subparsers(dest="command")
    w = sub.add_parser("write", help="check target for secrets and write an active review guard policy file")
    w.add_argument("--out", type=Path, required=True)
    w.add_argument("--root", type=Path, required=True)
    w.add_argument("--writable", type=Path, action="append", required=True)
    w.add_argument("--forbid", action="append", default=[])
    w.add_argument("--forbid-glob", action="append", default=[])
    c = sub.add_parser("close", help="deactivate a review guard policy file")
    c.add_argument("--guard", type=Path, required=True)
    args = parser.parse_args(argv)

    if args.hook:
        raw = sys.stdin.read()
        try:
            event = json.loads(raw) if raw.strip() else {}
        except ValueError:
            return 0
        try:
            reason = evaluate(event)
        except Exception as error:  # noqa: BLE001 - an exit 1 would let the call through: a failure blocks it
            reason = f"Review guard failed ({type(error).__name__}); the call is blocked."
        if reason:
            print(reason, file=sys.stderr)
            return 2
        return 0
    if args.command == "write":
        payload = write_policy(args.out, args.root, args.writable, args.forbid, args.forbid_glob)
        result = {
            "out": args.out.as_posix(),
            "forbidden": len(payload["forbidden_paths"]),
            "secretlint": payload["secretlint"]["status"],
            "secretlint_flagged": payload["secretlint"].get("flagged_files", 0),
        }
        if payload["secretlint"]["status"] == "gap":
            result["secretlint_error"] = payload["secretlint"].get("error", "")
        print(json.dumps(result))
        return 0
    if args.command == "close":
        close_policy(args.guard)
        print(json.dumps({"closed": args.guard.as_posix()}))
        return 0
    parser.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
