"""The environment of each Node restore and application in the dynamic runner."""
from __future__ import annotations

import posixpath
import shlex
from pathlib import PurePosixPath

from daodan.core import preparation
from daodan.formats import detection


def toolchains_at(stated, root: str) -> list[dict]:
    """Prefer the nearest native runtime declaration. A Dockerfile describes its image at that root."""
    nearest: dict[str, tuple[tuple[int, bool], list[dict]]] = {}
    for item in stated:
        tool = item.get("tool")
        if tool not in ("node", "bun") or not item.get("declared_in"):
            continue
        source = item["declared_in"].partition("#")[0]
        directory = preparation._folder(source)
        if not preparation._inside(root, directory):
            continue
        depth = 0 if directory == "." else directory.count("/") + 1
        native = detection.linguist_name(PurePosixPath(source)) != ["Dockerfile"]
        rank = (depth, native)
        if tool not in nearest or rank > nearest[tool][0]:
            nearest[tool] = (rank, [])
        if rank == nearest[tool][0]:
            nearest[tool][1].append(item)
    return [item for _, items in nearest.values() for item in items]


def _parents(folder: str, manifests: dict) -> list[str]:
    return [root for root in sorted(manifests, key=len, reverse=True) if preparation._inside(folder, root)]


def corepack_names(folder: str, manifests: dict) -> bool:
    """Whether a manifest at `folder` or above names its package manager where Corepack reads it itself."""
    return any(manifest.get("packageManager") or (isinstance(dev, dict) and dev.get("packageManager"))
               for manifest in (manifests[root] for root in _parents(folder, manifests))
               for dev in [manifest.get("devEngines")])


def pnpm(folder: str, manifests: dict, read) -> dict | None:
    """The pnpm of a folder Corepack finds no declaration for (`corepack_names`): an installable version from
    engines.pnpm, then the pnpm that reads the lockfile format, when known. The one place that decides it, for the
    runner's folders (`plan`) and for the default of the other restores (`preparation.node_prepare`)."""
    if corepack_names(folder, manifests):
        return None
    for root in _parents(folder, manifests):
        engines = manifests[root].get("engines")
        version = engines.get("pnpm") if isinstance(engines, dict) else None
        if isinstance(version, str) and preparation.EXACT.fullmatch(version):
            return {"version": version, "declared_in": posixpath.join(root, "package.json#engines.pnpm")}
        if version:
            break
    lock = posixpath.normpath(f"{folder}/pnpm-lock.yaml")
    try:
        fmt = (preparation.pnpm_lock_version(read(lock) or "") or "").partition(".")[0]
    except OSError:
        return None
    return {"version": preparation.PNPM_LOCKS[fmt], "declared_in": lock} if fmt in preparation.PNPM_LOCKS else None


def plan(roots, restores: dict, manifests: dict, read, stated) -> dict:
    """Resolve the same per-directory environment for dependency restores, lifecycle scripts and app commands."""
    pnpms = {folder: pnpm(folder, manifests, read) for folder in restores.get("pnpm", ())}
    owners = {folder: manager for manager, folders in restores.items() for folder in folders}
    scopes, chains = {}, {}
    for root in sorted({*(posixpath.normpath(root or ".") for root in roots), *owners}):
        declarations = toolchains_at(stated, root)
        # Install one set of shims for identical requirements, outside the global executable directory.
        versions = tuple(sorted({(item["tool"], str(item.get("version") or "")) for item in declarations
                                 if preparation.EXACT.fullmatch(str(item.get("version") or ""))}))
        valid = [item for item in declarations if (item["tool"], str(item.get("version") or "")) in versions]
        if versions and versions not in chains:
            bin_dir = f"{preparation.T}/node-env/{len(chains)}/bin"
            chains[versions] = (bin_dir, preparation.toolchains(valid, bin_dir=bin_dir))
        owner = max((folder for folder in owners if preparation._inside(root, folder)),
                    key=lambda folder: (folder != ".", len(folder)), default=None)
        manager = pnpms.get(owner) if owners.get(owner) == "pnpm" else None
        scopes[root] = {
            "bin": chains[versions][0] if versions else "",
            "pnpm": manager,
            "manager": owners.get(owner),
            "declared": declarations,
            "failure": preparation.base.failure_marker(owners[owner], owner) if owner else "",
            "required": sorted({tool for tool, _ in versions}),
            "conflict": len(versions) != len({tool for tool, _ in versions}),
        }
    return {
        "scopes": scopes,
        "lines": [line for _, chain in chains.values() for line in chain["lines"]],
        "files": list(dict.fromkeys(file for _, chain in chains.values() for file in chain["files"])),
        "hosts": tuple(dict.fromkeys(host for _, chain in chains.values() for host in chain["hosts"])),
        "gaps": [gap for _, chain in chains.values() for gap in chain["gaps"]],
    }


def prefix(scope: dict) -> str:
    """Environment assignments for a command run with this directory's tools."""
    path = f'PATH={preparation.T}/corepack/bin:{scope["bin"]}:"$PATH" ' if scope.get("bin") else ""
    if pin := scope.get("pnpm"):
        cache = shlex.quote(f"{preparation.HOME}/corepack/pnpm-{pin['version']}")
        return f"{path}COREPACK_HOME={cache} COREPACK_DEFAULT_TO_LATEST=0 "
    return path


def restore(scope: dict, line: str, *, install: bool = True) -> str:
    """Apply the scope to a complete shell recipe, including nested lifecycle commands."""
    env = prefix(scope)
    if scope.get("failure"):
        env += f'DAODAN_RESTORE_FAILURE={scope["failure"]} '
    if not env:
        return line
    pin = scope.get("pnpm")
    activate = ""
    if pin and install:
        version = shlex.quote(f"pnpm@{pin['version']}")
        activate = (f"{preparation.COREPACK_INSTALL}; {preparation.COREPACK}; "
                    f"corepack install -g {version} >&2 || {{ echo 'DAODAN-MISSING {version}' >&2;"
                    ' touch "$DAODAN_RESTORE_FAILURE"; exit 1; }; ')
    # Other target folders still get their own preparation if this one failed.
    return f"{env}sh -c {shlex.quote(activate + line)} || true"


def verify(scope: dict) -> str:
    """Check that the restore succeeded and that each declared executable was prepared."""
    if scope.get("conflict"):
        return "false"
    checks = [f'test ! -f {scope["failure"]}'] if scope.get("failure") else []
    checks += [f'test -x {scope["bin"]}/{tool}' for tool in scope.get("required", ())]
    # npm ships its own semver implementation with Daodan's pinned Node.
    # A range can admit the installed runtime, even when it cannot select a concrete install.
    semver = f"{preparation.T}/node/lib/node_modules/npm/node_modules/semver"
    judge = shlex.quote(f"process.exit(require('{semver}').satisfies(process.argv[1], process.argv[2]) ? 0 : 1)")
    for requirement in scope.get("declared", ()):
        version = str(requirement.get("version") or "")
        tool = requirement["tool"]
        # nvm's LTS selectors name a release line. Node itself exposes its LTS codename.
        alias = version.lower()
        if tool == "node" and (alias == "lts" or alias.startswith("lts/")):
            name = "*" if alias == "lts" else alias.removeprefix("lts/")
            lts = shlex.quote("const lts = process.release.lts; process.exit(typeof lts === 'string' && "
                              "(process.argv[1] === '*' || lts.toLowerCase() === process.argv[1]) ? 0 : 1)")
            checks.append(f'{prefix(scope)}node -e {lts} -- {shlex.quote(name)}')
        elif version and not preparation.EXACT.fullmatch(version):
            checks.append(f'v=$({prefix(scope)}{tool} --version)'
                          f' && {preparation.T}/node/bin/node -e {judge} -- "$v" {shlex.quote(version)}')
    return " && ".join(checks) or ":"
