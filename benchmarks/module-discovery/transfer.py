"""Evaluate the frozen pnpm link reader on Git objects outside the discovery sample."""
import argparse
import json
from pathlib import Path, PurePosixPath
import posixpath
import subprocess
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from daodan.core.premap import node_workspaces, npm_lock  # noqa: E402

PINS = {
    "vuejs/core": "ea9e52cae8bf2cff3ea2c0163df772100d487ecd",
    "vitejs/vite": "52ae00d49dfed4435783c44792503f85e5b84f6a",
    "vitest-dev/vitest": "75932fb5f4aa915720852f1fda5272961ddefc70",
    "withastro/astro": "d4236dfaa5378df5fa37b51df188ce3292aa9dc2",
    "sveltejs/kit": "c44eb6ca8af5e80f4681bd7f8cd417e5600a8c92",
    "unocss/unocss": "230861ff5cc68789097257095f0da567629df2e3",
    "TanStack/query": "40991b1632e48d50b43c0016fdf4253bd78bc62e",
}
FIELDS = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")


def measure(directory, sha):
    def blob(name):
        return subprocess.check_output(["git", "cat-file", "blob", f"{sha}:{name}"], cwd=directory)

    importers = npm_lock._pnpm_lock(blob("pnpm-lock.yaml").decode())["importers"]
    manifests = {folder: json.loads(blob(PurePosixPath(folder) / "package.json")) for folder in importers}
    # Inject exactly the same membership on both sides. No evidence of a resolved link
    # should survive when the importer records are withheld.
    command = node_workspaces.command(".", "pnpm")
    answer = {"returncode": 0, "root": "/work",
              "stdout": json.dumps([{"path": f"/work/{path}"} for path in manifests])}

    def links(table):
        inventory = SimpleNamespace(_pnpm_importers={".": table})
        members, gaps = node_workspaces.read(command, answer, manifests, inventory)
        return {(folder, name) for folder, deps in members.items() for name in deps}, len(gaps)

    requested = {(folder, name) for folder, manifest in manifests.items() for field in FIELDS
                 for name, spec in manifest.get(field, {}).items() if str(spec).startswith("workspace:")}
    try:
        actual, gaps = links(importers)
        control, _ = links({})
    except ValueError as error:
        return {"importers": len(importers), "requests": len(requested),
                "unavailable": "name collision" if str(error) == "ambiguous workspace name" else "invalid model"}
    # Check every returned name against the local manifest and the exact physical target.
    supported = set()
    for folder, name in actual:
        if not any(name in manifests[folder].get(field, {}) for field in FIELDS):
            continue
        for field in FIELDS:
            item = importers[folder].get(field, {}).get(name)
            version = item.get("version") if isinstance(item, dict) else item
            if isinstance(version, str) and version.startswith("link:"):
                target = posixpath.normpath(posixpath.join(folder, version[5:]))
                if target != folder and manifests.get(target, {}).get("name") == name:
                    supported.add((folder, name))
    return {"importers": len(importers), "requests": len(requested), "matched": len(requested & supported),
            "other_links": len(supported - requested), "unsupported": len(actual - supported),
            "missing": sorted(requested - supported), "gaps": gaps, "without_resolutions": len(control)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objects", type=Path, help="directory with one bare Git repository per owner")
    args = parser.parse_args()
    for repo, sha in PINS.items():
        try:
            result = measure(args.objects / repo.split("/")[0], sha)
        except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
            result = {"unavailable": type(error).__name__}
        print(json.dumps({"repository": repo, "commit": sha, **result}), flush=True)
