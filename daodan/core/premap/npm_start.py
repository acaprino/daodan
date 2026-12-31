"""Source: how a Node package says it starts and builds, read from its `package.json`, never run.

`starts` entries `{root, mode, runner, argv, declared_in, port, needs_build}` for the `dev` and `start` scripts, and one
for an Electron app, a package with a `main` and the `electron` dependency: Electron's own command, `electron .` in its
folder, through the package's manager (`npm exec`, `bun x`), on the `webview` surface with its `pilot`, which the
exploration launches (`dynamic/explore.cjs`); a `main` the snapshot does not hold is built first. A Tauri app, a package
whose `tauri` script is Tauri's own CLI (its templates' one) beside a `src-tauri` with a `Cargo.toml` and one of the
configurations the CLI reads (`TAURI`), starts with the CLI's development command, on `webview` with its pilot; a folder
that serves a page (`dev`, `start`) starts with that one, and the window is the other choice. The configuration is not read:
the CLI does (`benchmarks/project-model/tauri-start.md`, «The configuration and the page»). Any `src-tauri` folder with
`Cargo.toml` and a Tauri configuration that also declares official mobile signs (`TAURI_MOBILE`: `tauri.{android,ios}.conf.*`,
`Tauri.{android,ios}.toml`, or `gen/{android,apple}`) emits `targets` `{root, surface, technology, declared_in}` so `dynamic.app`
emits `ui_execution_deferred:<surface>` without stopping the desktop/web exploration. `builds` entries `{root, runner, argv, declared_in}` for `build`; `argv` is the command, `<runner> run <script>`, the
one the package declares (`docs/reference/build-tools/families/node.md`, «Model (step 4)»). A script states no surface: the technologies
of its module decide it (`dynamic.app.surface`). The runner is the one of the nearest lockfile, the folder's or above it
(`pnpm-lock.yaml`, `yarn.lock`, `bun.lock`, `bun.lockb`), else the one the nearest `packageManager` names (the field
corepack reads; the restore reads it too, `preparation.node_restores`), else npm.

Each script is read from its syntax tree (`premap/shell.py`, tree-sitter bash: no official tool reads an npm script,
and a regular expression is not for a language with a grammar). `port` is a decimal literal: `--port N`,
`--port=N`, `-p N` or `PORT=N`, never a default. `needs_build` is true for the closed table of production servers that read compiled
output (`next start`, `nuxt start`, `vite preview`, `astro preview`) and for `node` run on a file the snapshot does
not hold (built output is no part of the checkout); a build the package does not declare is a
`build_command_missing` gap. A script that only runs a test runner or a checker, or names a CLI that wants a
subcommand and has none (`tauri`), is no start: a `no_start_command` gap says which.

shortcut: only `node`'s file is checked, its first argument that is no flag; the executor ignores the module's
`toolchains`. Upgrade when a project needs it.
"""
from __future__ import annotations

import posixpath
from pathlib import Path, PurePosixPath

from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.module_inventory import _join

from daodan.core.premap import npm_lock, npm_wrappers, shell
from daodan.formats import register

NAME, VERSION, RANK = "npm-start", "daodan/premap/v9", "reader"
MODES = ("dev", "start")
LOCKFILES = (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"), ("bun.lockb", "bun"),
             ("package-lock.json", "npm"), ("npm-shrinkwrap.json", "npm"))
BUILT_FIRST = {("next", "start"), ("nuxt", "start"), ("vite", "preview"), ("astro", "preview")}
NOT_STARTS = {"jest", "vitest", "mocha", "ava", "tap", "cypress",  # test runners
              "tsc", "vue-tsc", "svelte-check", "eslint", "stylelint", "prettier"}  # checkers
NEEDS_SUBCOMMAND = {"tauri", "wails"}
EXEC = {"bun": ["bun", "x"]}  # how a manager runs a program of the package's dependencies; the others, `exec`
TAURI = ("tauri.conf.json", "tauri.conf.json5", "Tauri.toml")  # the configurations Tauri's CLI looks for
# Official Tauri v2 mobile signs (`tauri-utils/src/config/parse.rs`, `tauri-cli/src/mobile/mod.rs`): platform config files
# and initialized mobile project directories under `src-tauri/`.
TAURI_MOBILE = (
    ("android", ("tauri.android.conf.json", "tauri.android.conf.json5", "Tauri.android.toml"), "gen/android"),
    ("ios", ("tauri.ios.conf.json", "tauri.ios.conf.json5", "Tauri.ios.toml"), "gen/apple"),
)
MAIN = ("", ".js", ".cjs", ".mjs", "/index.js")  # what Node finds a `main` by (its CommonJS resolution), in that order
_LOCKS = {manager: [file for file, its in LOCKFILES if its == manager] for _, manager in LOCKFILES}
# The sources, and the `bin/www` of Express' generator, are what `node` or a `main` runs with no build first. Tauri's
# CLI puts the last two of its own at the top of a mobile project, which makes the folder one of the snapshot's.
PROJECT_FILES = {
    "npm": _LOCKS["npm"], "yarn": _LOCKS["yarn"], "bunsh": _LOCKS["bun"],
    "pnpm": (*_LOCKS["pnpm"], "pnpm-workspace.yaml"), "cargo": "src-tauri/Cargo.toml",
    "tauri": [f"src-tauri/{name}" for name in (*TAURI, *(name for _, configs, _ in TAURI_MOBILE for name in configs),
                                               "gen/android/settings.gradle", "gen/apple/project.yml")],
    "express": "bin/www", "javascript": register.sources("javascript"), "typescript": register.sources("typescript"),
}


def _commands(script: str, path: str, gaps: list[dict]) -> list[tuple[dict, str, list[str]]] | None:
    """The commands of a script (`shell.commands`): `(assignments, name, arguments)`, the program's name without its
    folder; None where the bash grammar is not available."""
    found = shell.package_script(script, path, gaps)
    return None if found is None else [(assigned, PurePosixPath(words[0]).name, words[1:]) for assigned, words in found]


def _with_forwarded(
    commands: list[tuple[dict, str, list[str]]],
    inherited_env: dict[str, str],
    extra_args: list[str],
) -> list[tuple[dict, str, list[str]]]:
    if not commands:
        return []
    merged = [({**inherited_env, **env}, name, list(args)) for env, name, args in commands]
    if extra_args:
        last_env, last_name, last_args = merged[-1]
        merged[-1] = (last_env, last_name, [*last_args, *extra_args])
    return merged


def _expanded_commands(
    mode: str,
    rel: str,
    scripts: dict,
    wireit: dict | None,
    gaps: list[dict],
) -> list[tuple[dict, str, list[str]]] | None:
    """Expand local script dispatches, Wireit, npm-run-all (`run-s`/`run-p`) and Concurrently from `scripts[mode]`."""
    script_cache: dict[str, list[tuple[dict, list[str]]] | None] = {}
    wireit_cache: dict[str, list[tuple[dict, list[str]]] | None] = {}

    def _parse_script(name: str) -> list[tuple[dict, list[str]]] | None:
        if name not in script_cache:
            raw = scripts.get(name)
            script_cache[name] = (
                shell.package_script(raw, f"{rel}#scripts.{name}", gaps)
                if isinstance(raw, str) and raw.strip()
                else []
            )
        return script_cache[name]

    def _parse_wireit_cmd(name: str, cmd: str) -> list[tuple[dict, list[str]]] | None:
        if name not in wireit_cache:
            wireit_cache[name] = shell.package_script(cmd, f"{rel}#wireit.{name}.command", gaps)
        return wireit_cache[name]

    def _walk_steps(
        steps: list[tuple[dict, list[str]]],
        current: str | None,
        seen: frozenset[str],
        depth: int,
    ) -> list[tuple[dict, str, list[str]]] | None:
        out: list[tuple[dict, str, list[str]]] = []
        for assigned, words in steps:
            env, argv = npm_wrappers.unwrap_env(assigned, words)
            if not argv:
                continue
            if depth < npm_wrappers.DEPTH and (extra := npm_wrappers.wireit_invocation(argv)) is not None:
                entry = npm_wrappers.wireit_entry(wireit, current) if current else None
                if entry is None:
                    out.append((env, "wireit", extra))
                    continue
                before = len(out)
                for dep in entry["local_dependencies"]:
                    if dep in seen:
                        continue
                    dep_entry = npm_wrappers.wireit_entry(wireit, dep)
                    # When `wireit.<mode>` has its own command, non-service dependencies are build prerequisites;
                    # when `wireit.<mode>` is an aggregator without a command, all local dependencies are followed.
                    if entry["command"] is not None and not (dep_entry and dep_entry["service"]):
                        continue
                    sub = _walk_script(dep, seen | {dep}, depth + 1)
                    if sub is None:
                        return None
                    out.extend(_with_forwarded(sub, env, []))
                if entry["command"] is not None:
                    cmd_steps = _parse_wireit_cmd(current, entry["command"])
                    if cmd_steps is None:
                        return None
                    sub = _walk_steps(cmd_steps, None, seen, depth + 1)
                    if sub is None:
                        return None
                    out.extend(_with_forwarded(sub, env, extra))
                elif len(out) == before and len(entry["dependencies"]) > len(entry["local_dependencies"]):
                    # Cross-package-only Wireit target (`dependencies: ["./packages/app:dev"]`): keep as a valid start.
                    out.append((env, "wireit", extra))
                continue
            if depth < npm_wrappers.DEPTH and (groups := npm_wrappers.parse_npm_run_all(argv, scripts)) is not None:
                for group in groups:
                    for target, passed in group["tasks"]:
                        if target in seen or target not in scripts:
                            continue
                        sub = _walk_script(target, seen | {target}, depth + 1)
                        if sub is None:
                            return None
                        out.extend(_with_forwarded(sub, env, passed))
                continue
            if depth < npm_wrappers.DEPTH and (items := npm_wrappers.parse_concurrently(argv, scripts)) is not None:
                for item in items:
                    if item["kind"] == "script":
                        target, passed = item["script"], item["args"]
                        if target in seen or target not in scripts:
                            continue
                        sub = _walk_script(target, seen | {target}, depth + 1)
                        if sub is None:
                            return None
                        out.extend(_with_forwarded(sub, env, passed))
                    else:
                        site = f"{rel}#scripts.{current or mode}"
                        sub_steps = shell.package_script(item["command"], site, gaps)
                        if sub_steps is None:
                            return None
                        sub = _walk_steps(sub_steps, None, seen, depth + 1)
                        if sub is None:
                            return None
                        out.extend(_with_forwarded(sub, env, []))
                continue
            target, passed = npm_wrappers.dispatched(argv, scripts)
            if target and target in scripts:
                if depth < npm_wrappers.DEPTH and target not in seen:
                    sub = _walk_script(target, seen | {target}, depth + 1)
                    if sub is None:
                        return None
                    out.extend(_with_forwarded(sub, env, passed))
                continue
            out.append((env, PurePosixPath(argv[0]).name, argv[1:]))
        return out

    def _walk_script(name: str, seen: frozenset[str], depth: int) -> list[tuple[dict, str, list[str]]] | None:
        if name in scripts:
            steps = _parse_script(name)
            if steps is None:
                return None
            return _walk_steps(steps, name, seen, depth)
        entry = npm_wrappers.wireit_entry(wireit, name)
        if entry is None:
            return []
        steps = [({}, ["wireit"])]
        return _walk_steps(steps, name, seen, depth)

    return _walk_script(mode, frozenset({mode}), 0)


def _subcommand(arguments: list[str]) -> str | None:
    return next((text for text in arguments if not text.startswith("-")), None)


def _is_start(name: str, arguments: list[str]) -> bool:
    return not (name in NOT_STARTS or _subcommand(arguments) == "test" or (name == "node" and "--test" in arguments)
                or (name in NEEDS_SUBCOMMAND and not arguments))


def _unbuilt(commands, root: str, context) -> bool:
    """Whether `node` runs a file of the module that the snapshot does not hold (a literal path, no variable)."""
    for _, name, arguments in commands:
        target = _subcommand(arguments) if name == "node" else None
        if target and not any(mark in target for mark in "$*?"):
            path = posixpath.normpath(posixpath.join(root, target))
            if path not in context.inventory.headers and path not in context.inventory.directories:
                return True
    return False


def _electron(root: str, rel: str, manifest: dict, runner: str, context) -> dict | None:
    """The start of an Electron app (see the module's docstring); None for a package that is none."""
    main = manifest.get("main")
    held = {**(manifest.get("dependencies") or {}), **(manifest.get("devDependencies") or {})}
    if not isinstance(main, str) or not main.strip() or "electron" not in held:
        return None
    path = posixpath.normpath(posixpath.join(root, main))
    return {"root": root, "mode": "start", "runner": runner, "argv": [*EXEC.get(runner, [runner, "exec"]), "electron", "."],
            "declared_in": f"{rel}#main", "port": None, "surface": "webview", "pilot": "electron",
            "needs_build": not any(path + end in context.inventory.headers for end in MAIN)}


def _tauri(root: str, rel: str, scripts: dict, runner: str, context, gaps: list[dict]) -> dict | None:
    """The start of a Tauri app (see the module's docstring); None for a package that is none. npm alone takes the words of
    a script after `--`."""
    script = scripts.get("tauri")
    if not isinstance(script, str):
        return None
    folder, headers = posixpath.normpath(posixpath.join(root, "src-tauri")), context.inventory.headers
    if f"{folder}/Cargo.toml" not in headers or not any(f"{folder}/{name}" in headers for name in TAURI):
        return None
    if [(name, words) for _, name, words in _commands(script, f"{rel}#scripts.tauri", gaps) or ()] != [("tauri", [])]:
        return None
    return {"root": root, "mode": "dev", "runner": runner,
            "argv": [runner, "run", "tauri", *(["--"] if runner == "npm" else []), "dev", "--no-watch"],
            "declared_in": f"{rel}#scripts.tauri", "port": None, "surface": "webview", "pilot": "tauri", "needs_build": False}


def _tauri_targets(context) -> list[dict]:
    """Mobile targets declared by any `src-tauri` folder in the snapshot (`TAURI_MOBILE`): one entry per `(root, surface)`,
    preferring the platform configuration file over the generated mobile project folder."""
    by_dir: dict[str, set[str]] = {}
    for path in context.inventory.headers:
        folder, _, name = path.rpartition("/")
        if folder == "src-tauri" or folder.endswith("/src-tauri"):
            by_dir.setdefault(folder, set()).add(name)
    found = []
    for tauri_dir, held in sorted(by_dir.items()):
        if "Cargo.toml" not in held or not (held & set(TAURI)):
            continue
        root = "." if tauri_dir == "src-tauri" else tauri_dir[: -len("/src-tauri")]
        for surface, configs, gen_sub in TAURI_MOBILE:
            declared = next((f"{tauri_dir}/{name}" for name in configs if name in held), None)
            if declared is None:
                gen_path = f"{tauri_dir}/{gen_sub}"
                prefix = f"{gen_path}/"
                if gen_path in context.inventory.directories or any(
                        path.startswith(prefix) for path in context.inventory.headers):
                    declared = gen_path
            if declared is not None:
                found.append({"root": root, "surface": surface, "technology": "tauri", "declared_in": declared})
    return found


def _port(commands) -> int | None:
    for assigned, name, arguments in commands:
        if not _is_start(name, arguments):
            continue
        if assigned.get("PORT", "").isdigit():
            return int(assigned["PORT"])
        for index, text in enumerate(arguments):
            if text.startswith("--port=") and text[7:].isdigit():
                return int(text[7:])
            if text in ("--port", "-p") and index + 1 < len(arguments) and arguments[index + 1].isdigit():
                return int(arguments[index + 1])
    return None


def locked_manager(folder: str, inventory) -> str | None:
    """A lock the snapshot leaves out (ignored by Git, or too large) is looked for on disk, in a folder it holds."""
    for lockfile, name in LOCKFILES:
        rel = _join(folder, lockfile)
        if rel in inventory.headers or (folder in inventory.directories and (Path(inventory.root) / rel).is_file()):
            return name
    return None


def scope(root: str, inventory, named: dict[str, str]) -> tuple[str, str]:
    """The lockfile's executor, else the manager `named` (folder -> the one its `packageManager` names) gives, in the
    folder or the nearest above it."""
    folder = root
    while True:
        if manager := locked_manager(folder, inventory):
            return folder, manager
        if _join(folder, "pnpm-workspace.yaml") in inventory.headers:
            return folder, "pnpm"
        if folder in named:
            return folder, named[folder]
        if folder == ".":
            return ".", "npm"
        folder = PurePosixPath(folder).parent.as_posix()


def runner(root: str, inventory, named: dict[str, str]) -> str:
    return scope(root, inventory, named)[1]


def named(manifests: dict[str, dict]) -> dict[str, str]:
    """Folder -> the manager its `packageManager` names (`<name>@<version>`, as corepack writes it)."""
    return {folder: name for folder, manifest in manifests.items()
            for name in [str(manifest.get("packageManager") or "").split("@")[0].strip()] if name}


def run(context: FactContext) -> FactResult | None:
    starts, builds, gaps = [], [], []
    manifests = npm_lock.manifests(context)
    managers = named(manifests)
    for root, manifest in manifests.items():
        rel = "package.json" if root == "." else f"{root}/package.json"
        manager = runner(root, context.inventory, managers)
        if manager not in ("npm", "yarn", "pnpm", "bun"):
            gaps.append({"kind": "model_partial", "path": rel,
                         "detail": "Unsupported packageManager. Workspace membership remains unverified."})
            continue
        electron = _electron(root, rel, manifest, manager, context)
        starts += [electron] if electron else []
        scripts = manifest.get("scripts")
        if not isinstance(scripts, dict):
            continue
        tauri = _tauri(root, rel, scripts, manager, context, gaps)
        starts += [tauri] if tauri else []
        if isinstance(scripts.get("build"), str):
            builds.append({"root": root, "runner": manager, "argv": [manager, "run", "build"],
                           "declared_in": f"{rel}#scripts.build"})
        wireit = manifest.get("wireit") if isinstance(manifest.get("wireit"), dict) else None
        for mode in MODES:
            script = scripts.get(mode)
            if not isinstance(script, str) or not script.strip():
                continue
            commands = _expanded_commands(mode, rel, scripts, wireit, gaps)
            if commands is None:
                continue
            if not any(_is_start(name, arguments) for _, name, arguments in commands):
                gaps.append({"kind": "no_start_command", "path": rel, "script": mode,
                             "detail": f"{rel}: the `{mode}` script runs only a test runner, a checker or a CLI "
                                       "without its subcommand: it starts nothing"})
                continue
            starts.append({"root": root, "mode": mode, "runner": manager, "argv": [manager, "run", mode],
                           "declared_in": f"{rel}#scripts.{mode}", "port": _port(commands),
                           "needs_build": _unbuilt(commands, root, context) or any(
                               (name, _subcommand(arguments)) in BUILT_FIRST for _, name, arguments in commands)})
    for entry in starts:
        if entry["needs_build"] and not any(build["root"] == entry["root"] for build in builds):
            path = entry["declared_in"].split("#")[0]
            gaps.append({"kind": "build_command_missing", "path": path,
                         "detail": f"{entry['declared_in']} starts what reads compiled output and the "
                                   "package declares no `build` script"})
    targets = _tauri_targets(context)
    if not starts and not builds and not targets and not gaps:
        return None
    facts = {key: sorted(value, key=lambda item: (item["root"], item["declared_in"]))
             for key, value in (("starts", starts), ("builds", builds), ("targets", targets)) if value}
    return {"facts": facts, "gaps": gaps}
