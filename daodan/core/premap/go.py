"""Source: the go command's model of every Go module, nested ones too.

`commands` describes, for Daodan's container: `go env -json GOPROXY`; in each folder holding a `go.work`, `go
work edit -json`; in each folder holding a `go.mod`, `go mod edit -json` (requirements as written), `go list -m
-json` (main modules) and `go list -e -json ./...` (packages), with
`GOWORK=off` and, for a module under a `go.work`, also in workspace mode. `-mod=readonly` and
`GOTOOLCHAIN=local`: nothing is written in the project, no project code runs. `read` keeps, for each module,
the answers of the mode Go applies to it (workspace mode when a `go.work` uses it, `GOWORK=off` when Go refuses that
workspace). A command that fails is a `model_failed` gap with its stderr.
Each package the go command names `main` (`Name`) with files to build (`GoFiles`) is a start of its module, `go run
./<dir>` in the module's folder, its folder `Dir` as `go list` gives it, declared by the module's go.mod with the
package's import path; no port, no build first (`go run` builds), its `program` the file `go install` would write
(`Target`). One that depends on a toolkit's application package (`WINDOWS`, among the
`Deps` the go command resolves for it) is on the `desktop` surface: the toolkit opens its window there. `Deps` holds
what the package imports, itself or through another, so a program that imports the package and opens no window reads as
one too: `reaches` says the surface is inferred (`dynamic.app.stated`). These toolkits compile the C code of their
window library the first time, which can take minutes, so the module's programs with windows are built first (`go build`
into the go command's cache; `-o /dev/null` writes no program in the project): the start's wait is for its window alone.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core import graph_algorithms
from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted
from daodan.core.paths import inside
from daodan.core.premap import origins
from daodan.formats import register

NAME, VERSION, RANK = "go", "1.27.3", "model"  # the Go release Daodan pins (`resolve_edges.GO_VERSION`)
CACHE_KEYS = ("go-starts-and-requirements-v10", "go-window-builds-v1")
# `go list` reads the sources: a package's name and its imports.
PROJECT_FILES = {"golang": ("go.mod", "go.sum", "go.work", "go.work.sum", *register.sources("go"))}
# The package a program of each toolkit creates its windows from, by its import path. Wails, whose program needs its own
# command and build tags to start, is no `go run`: left out.
WINDOWS = {"fyne.io/fyne/v2/app": "fyne", "gioui.org/app": "gio"}
ENV = {"GOFLAGS": "-mod=readonly", "GOTOOLCHAIN": "local", "CGO_ENABLED": "1"}
OFF = {**ENV, "GOWORK": "off"}


def _parent(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def _stream(text: str) -> list:
    """The JSON values `go list -json` prints one after the other."""
    decoder, out, at, text = json.JSONDecoder(), [], 0, text.strip()
    while at < len(text):
        value, at = decoder.raw_decode(text, at)
        out.append(value)
        while at < len(text) and text[at].isspace():
            at += 1
    return out


def _replacements(data: dict | None) -> dict:
    """Index the directives once, including replacements for a specific version."""
    return {(r["Old"]["Path"], r["Old"].get("Version") or ""): r["New"]
            for r in (data or {}).get("Replace") or []}


def _target(rules: dict, asked: tuple) -> dict | None:
    """What the `replace` lines of one file put in the place of a release: its own line before the general one."""
    return rules.get(asked) or rules.get((asked[0], ""))


def _contested(work: dict, members: dict) -> set[str]:
    """The modules for which Go refuses a workspace, because its members replace them differently: two members give one line
    different targets and the go.work replaces that module at no version (`makeMainModules`, cmd/go/internal/modload/init.go),
    or the line for the very release asked differs from that of an earlier member (`replacementFrom`, modfile.go). `members`:
    folder -> what its go.mod replaces and the releases it asks for."""
    decided, lines, out = {path for path, _ in work}, {}, set()
    for folder, (rules, _) in members.items():
        for old, new in rules.items():
            target = new if new.get("Version") else posixpath.normpath(posixpath.join(folder, new["Path"]))
            if lines.setdefault(old, target) != target and old[0] not in decided:
                out.add(old[0])
    for asked in {one for _, requires in members.values() for one in requires if one in lines and not _target(work, one)}:
        earlier = None
        for rules, _ in members.values():
            if earlier and rules.get(asked, earlier) != earlier:
                out.add(asked[0])
            earlier = _target(rules, asked) or earlier
    return out


def _command(argv: list[str], cwd: str, env: dict, phase: str) -> dict:
    return {"tool": "go", "argv": argv, "cwd": cwd, "env": env, "phase": phase}


def commands(context: FactContext) -> list[NativeCommand] | None:
    files = context.inventory.files
    works = [_parent(rel) for rel in files if PurePosixPath(rel).name == "go.work"]
    mods = [_parent(rel) for rel in files if PurePosixPath(rel).name == "go.mod"]
    if not mods and not works:
        return None
    out = [_command(["go", "env", "-json", "GOPROXY"], ".", ENV, "execute")]
    out += [_command(["go", "work", "edit", "-json"], work, ENV, "execute") for work in works]
    for mod in mods:
        out.append(_command(["go", "mod", "edit", "-json"], mod, OFF, "execute"))
        for env in [OFF] + ([ENV] if any(inside(mod, work) for work in works) else []):
            out += [_command(["go", "list", "-m", "-json"], mod, env, "execute"),
                    _command(["go", "list", "-e", "-json", "./..."], mod, env, "prepare")]
    return out


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    answers = {(c["cwd"], " ".join(c["argv"]), c["env"].get("GOWORK")): r for c, r in zip(commands, results)}
    gaps, units, workspaces, toolchains, starts, builds = [], [], [], [], [], []
    root = next((r["root"] for r in results if r.get("root")), "/")

    def rel(path: str) -> str:
        value = posixpath.relpath(path, root)
        return "." if value in ("", ".") else value

    def answer(cwd, argv, mode, *, report=True):
        result = answers.get((cwd, argv, mode))
        if result is None or result["returncode"] != 0:
            if report and result is not None:
                gaps.append({"kind": "model_failed", "path": cwd,
                             "detail": f"{argv}: {quoted(result['stderr'] or result['stdout'])[-400:]}"})
            return None
        return result["stdout"]

    proxy = answer(".", "go env -json GOPROXY", None)
    if proxy is None:
        registries = None
    else:
        registries = []
        for entry in json.loads(proxy).get("GOPROXY", "").replace("|", ",").split(","):
            entry = entry.strip()
            if not entry or entry in ("off", "direct"):
                continue
            cleaned = origins.origin(entry)
            if cleaned and cleaned not in registries:
                registries.append(cleaned)
    declarations, answered = [], []  # the requirements, and the go.mod files that have all of theirs here
    work_replacements = {}
    for cwd, argv, _mode in [k for k in answers if k[1] == "go work edit -json"]:
        text = answer(cwd, argv, None)
        if text is None:
            continue
        data = json.loads(text)
        members = [posixpath.normpath(posixpath.join(cwd, use["DiskPath"])) if cwd != "." else
                   posixpath.normpath(use["DiskPath"]) for use in data.get("Use") or []]
        work_replacements[cwd] = _replacements(data)
        workspaces.append({"tool": "go", "root": cwd, "members": members})
        work = "go.work" if cwd == "." else f"{cwd}/go.work"
        toolchains += [{"tool": "go", "version": data[key], "declared_in": work} for key in ("Go", "Toolchain") if data.get(key)]
    mods = sorted({cwd for cwd, argv, _ in answers if argv == "go mod edit -json"})
    active = {}
    for mod in mods:
        nearest = max((w for w in workspaces if inside(mod, w["root"])),
                      key=lambda w: len(w["root"].split("/")) + (w["root"] != "."), default=None)
        if nearest and mod in nearest["members"]:
            active[mod] = nearest["root"]
    mode_of = {mod: None if mod in active else "off" for mod in mods}
    mains = {}  # folder -> module path. Separate workspaces can use the same path.
    unnamed = set()  # the folders whose go.mod Go reads and has no `module` line, often an empty file: nobody can ask for them
    replaced, asked = {}, {}  # folder -> what its go.mod replaces, and the releases it asks for
    list_failed = set()
    for mod in mods:
        edit = answer(mod, "go mod edit -json", "off", report=False)
        written = json.loads(edit) if edit is not None else {}
        replaced[mod] = _replacements(written)
        asked[mod] = [(r["Path"], r.get("Version")) for r in written.get("Require") or []]
        if name := (written.get("Module") or {}).get("Path"):
            mains[mod] = name
        elif edit is not None:
            unnamed.add(mod)
        listed_mod = answer(mod, "go list -m -json", mode_of[mod])
        if listed_mod is None and mode_of[mod] is None:
            # The go command refuses a whole workspace for one member. Each module still describes itself alone.
            mode_of[mod] = "off"
            listed_mod = answer(mod, "go list -m -json", "off")
        if listed_mod is None:
            list_failed.add(mod)
        for module in _stream(listed_mod or ""):
            if isinstance(module, dict) and module.get("Dir"):
                mains.setdefault(rel(module["Dir"]), module["Path"])
    contested = {w["root"]: _contested(work_replacements[w["root"]],
                                       {m: (replaced[m], asked[m]) for m in w["members"] if m in replaced}) for w in workspaces}
    for mod, work in active.items():
        # `go list -m` loads no required module, so it can succeed where Go refuses the packages of the same workspace.
        if contested[work] and mode_of[mod] is None and answer(mod, "go list -e -json ./...", None) is None:
            mode_of[mod] = "off"
    every_path_known = set(mods) <= mains.keys() | unnamed
    # A workspace may use a sibling outside its directory. That member need not discover this go.work itself.
    members = {w["root"]: {mains[m]: m for m in w["members"] if m in mains} for w in workspaces}
    # A member's `replace` holds for its whole workspace, after those of the go.work: Go keeps the last member's
    # (`replacementFrom`, cmd/go/internal/modload/modfile.go). Of a contested module each member has its own, as GOWORK=off
    # builds it, and the rest of the workspace stays. `go list -m all` gives the outcome alone: it downloads the whole graph
    # and does not say which go.mod writes a requirement.
    shared = {w["root"]: [(w["root"], work_replacements[w["root"]]),
                          *((m, replaced[m]) for m in reversed(w["members"]) if m in replaced)] for w in workspaces}
    builds_on, fetching = {}, set()  # folder -> those of the local modules it uses; the folders that leave a requirement to a registry
    for mod in mods:
        mode = mode_of[mod]
        module = next((m for m in _stream(answer(mod, "go list -m -json", mode, report=False) or "")
                       if isinstance(m, dict) and m.get("Dir") and rel(m["Dir"]) == mod), None)
        if module is None:
            if mod not in list_failed:
                gaps.append({"kind": "model_failed", "path": mod, "detail": "no go command named this module"})
            continue
        edit = answer(mod, "go mod edit -json", "off")
        written = json.loads(edit) if edit is not None else None  # None: go.mod unread, so no requirement is known
        listed = answer(mod, "go list -e -json ./...", mode, report=False)
        packages = [p for p in _stream(listed or "") if isinstance(p, dict)]
        manifest = rel(module.get("GoMod") or posixpath.join(root, mod, "go.mod"))
        config = {} if listed is None else {"packages": sorted(p["ImportPath"] for p in packages if p.get("ImportPath"))}
        ignored = sorted(rel(posixpath.join(p["Dir"], f)) for p in packages for f in p.get("IgnoredGoFiles") or [])
        if ignored:
            config["ignored_files"] = ignored
        cgo = [{"package": p["ImportPath"], "c_files": [rel(posixpath.join(p["Dir"], f)) for f in p.get("CFiles") or []]}
               for p in packages if p.get("CgoFiles")]
        if cgo:
            config["cgo"] = cgo
        if (written or {}).get("Replace"):
            config["replace"] = {r["Old"]["Path"]: r["New"]["Path"] + (f"@{r['New']['Version']}" if r["New"].get("Version") else "")
                                 for r in written["Replace"]}
        broken = [f"{p['ImportPath']}: {quoted((p.get('Error') or {}).get('Err'))[:160]}" for p in packages if p.get("Error")]
        if broken:
            gaps.append({"kind": "model_failed", "path": mod, "detail": "go list: " + "; ".join(broken[:5])})
        requires = (written or {}).get("Require") or []
        if written is not None:
            answered.append(manifest)
        # A module of the checkout is built from its folder only through a `replace` to a path, or when one
        # `go.work` lists both; otherwise Go takes the version it requires as published: no edge.
        depends = {}  # a local dependency's name, or its folder when the module there has another name -> its folder
        published = len(declarations)
        workspace = active.get(mod)
        # A `tool` line makes a program a dependency of the module, whose requirement is `// indirect` as a rule
        # (https://go.dev/ref/mod#go-mod-file-tool). The longest path that holds the program's is its module.
        tools = {max((one["Path"] for one in requires if inside(tool["Path"], one["Path"])), key=len, default=None)
                 for tool in (written or {}).get("Tool") or ()}
        for requirement in requires:
            indirect = requirement.get("Indirect", False) and requirement["Path"] not in tools
            name = requirement["Path"]
            local, remote = members[workspace].get(name) if workspace is not None else None, None
            if local is None:  # a member is never replaced (Go's own script `work_replace_main_module`)
                alone = workspace is None or name in contested[workspace]
                for folder, rules in [(mod, replaced[mod])] if alone else shared[workspace]:
                    if new := _target(rules, (name, requirement.get("Version"))):
                        if new.get("Version"):
                            remote = (new["Path"], new["Version"])
                        else:
                            local = posixpath.normpath(posixpath.join(folder, new["Path"]))
                        break
            if local is not None:
                if local in mods:
                    builds_on.setdefault(mod, set()).add(local)
                    if not indirect:
                        depends[name if mains.get(local) == name else local] = local
                else:
                    gaps.append({"kind": "model_partial", "path": manifest,
                                 "detail": f"{name} is replaced by a folder outside the known modules: {local}",
                                 "remedy": "Include the replacement module in the snapshot."})
            else:
                # The go command's Indirect flag describes a requirement, never an import or a selected release.
                package, version = remote or (name, requirement.get("Version"))
                declarations.append({"ecosystem": "go", "name": package, "declared_in": manifest,
                                     **({"version": version} if version else {}),
                                     **({"group": "indirect"} if indirect else {}),
                                     **({"alias": name} if package != name else {})})
        unit = {"name": module["Path"], "kind": "go-module", "root": mod, "manifest": manifest, "source_roots": [mod]}
        if written is not None and every_path_known:  # a module whose path is unknown may be one of its requirements
            unit["depends_on"] = sorted(depends)
            if roots := {name: folder for name, folder in depends.items() if mains.get(folder) == name}:
                unit["dependency_roots"] = roots
        if config:
            unit["config"] = config
        if len(declarations) > published:
            fetching.add(mod)
        units.append(unit)
        windows = []  # the packages of the module's programs with windows
        for package in packages:
            if package.get("Name") == "main" and package.get("GoFiles") and package.get("Dir"):
                where = posixpath.relpath(rel(package["Dir"]), mod)
                where = "." if where == "." else f"./{where}"
                window = next((path for path in WINDOWS if path in (package.get("Deps") or ())), None)
                starts.append({"root": mod, "mode": "run", "runner": "go",
                               "argv": ["go", "run", where],
                               "declared_in": f"{manifest}#{package['ImportPath']}", "port": None,
                               "needs_build": window is not None,
                               **({"program": posixpath.basename(package["Target"])} if package.get("Target") else {}),
                               **({"surface": "desktop", "reaches": {"chain": [rel(package["Dir"])],
                                                                     "tech": WINDOWS[window], "import": window}}
                                  if window else {})})
                windows += [where] if window else []
        if windows:
            builds.append({"root": mod, "runner": "go", "argv": ["go", "build", "-o", "/dev/null", *windows],
                           "declared_in": manifest})
        toolchains += [{"tool": "go", "version": v, "declared_in": manifest}
                       for v in (module.get("GoVersion"), (written or {}).get("Toolchain")) if v]
    for unit in units if registries is not None else ():  # a build compiles the local modules too, with what they download
        if fetching & graph_algorithms.reachable([unit["root"]], lambda folder: builds_on.get(folder, ())):
            unit["registries"] = registries
    return {"facts": {"units": units, "workspace": workspaces, "toolchains": toolchains,
                      **({"packages": declarations} if declarations else {}),
                      **({"starts": starts} if starts else {}),
                      **({"builds": builds} if builds else {})}, "gaps": gaps, "covers": {"packages": answered}}
