"""Compare the pinned archives of Renovate and OSV-Scalibr with the recorded review, and the pin of OSV-Scalibr with
the revision that Mercury compiles. The archives are *data*: never load a provider, its JS, Go, templates or presets.
Go only lists the packages that `scalibr/` links.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from daodan.core.languages import _treesitter  # noqa: E402

PINS = HERE / "sources.json"
MANAGERS = HERE.parent / "src/managers.json"
BASELINE = HERE / "readers.json"
SCALIBR = "github.com/google/osv-scalibr"
READERS = "extractor/filesystem"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def nodes(parser, text, kind):
    tree = parser.parse(text)
    if tree.root_node.has_error:
        raise ValueError("unrecognized Javascript syntax in manager metadata")
    return _treesitter.nodes_of_types("javascript", tree.root_node, (kind,))


def registered(parser, text):
    for call in nodes(parser, text, "call_expression"):
        if call.child_by_field_name("function").text == b"api.set":
            name = call.child_by_field_name("arguments").named_children[0]
            if name.type != "string":
                raise ValueError("dynamic registration needs review")
            yield json.loads(name.text)


def categories(parser, text):
    for var in nodes(parser, text, "variable_declarator"):
        if var.child_by_field_name("name").text == b"categories":
            return sorted(json.loads(var.child_by_field_name("value").text))
    return []


def fingerprints(archive, root, folder_of):
    """One digest for the sources of each folder. `folder_of` gives the folder of a path, and nothing for a file to
    leave out. The archive is read once, and nothing of it is written to disk."""
    groups = {}
    with tarfile.open(archive, "r|gz") as pkg:
        for member in pkg:
            if not member.isfile() or not member.name.startswith(root):
                continue
            path = PurePosixPath(member.name[len(root):])
            if folder := folder_of(path):
                groups.setdefault(folder, {})[str(path.relative_to(folder))] = digest(pkg.extractfile(member).read())
    return {folder: digest(json.dumps(files, sort_keys=True).encode()) for folder, files in groups.items()}


def manager_folder(path):
    """The manager a TypeScript file belongs to. Its tests, fixtures and mocks say nothing of what it does."""
    if path.suffix != ".ts" or path.name.endswith(".spec.ts") or any(part.startswith("__") for part in path.parts):
        return None
    return "/".join(path.parts[:-1][:2 if path.parts[0] == "custom" else 1])


def managers(archive, source, pin):
    parser, _ = _treesitter.get_parser("javascript")
    if parser is None:
        raise ValueError("JavaScript grammar required")
    root = "package/dist/modules/manager/"
    result, checks = {}, {}
    files = {}
    with tarfile.open(archive, "r|gz") as pkg:
        for member in pkg:
            if member.isfile() and (member.name in ("package/renovate-schema.json", "package/package.json")
                                    or member.name.startswith(root) and member.name.endswith(("/api.js", "/index.js"))):
                if member.name in files:
                    raise ValueError(f"duplicate archive entry {member.name}")
                files[member.name] = pkg.extractfile(member).read()
    schema = json.loads(files["package/renovate-schema.json"])
    meta = json.loads(files["package/package.json"])
    if (meta["name"], meta["license"], meta["version"], schema["x-renovate-version"]) != (
            "renovate", pin["license"], pin["version"], pin["version"]):
        raise ValueError("unexpected Renovate identity, version or license")
    # The package holds the managers compiled, and a new bundler changes the text of every one: read their sources.
    written = fingerprints(source, f'renovate-{pin["version"]}/lib/modules/manager/', manager_folder)
    for folder in ("", "custom/"):
        for name in registered(parser, files[root + folder + "api.js"]):
            key = "custom." + name if folder else name
            if key in result:
                raise ValueError(f"duplicate manager {key}")
            patterns = [] if folder else schema["definitions"][name]["default"].get("managerFilePatterns", [])
            result[key] = {"categories": categories(parser, files[f"{root}{folder}{name}/index.js"]),
                           "automatic": bool(patterns)}
            # Fingerprint source and upstream defaults for review. Mercury owns the actual file selectors.
            checks[key] = {"defaults": digest(json.dumps(patterns).encode()), "implementation": written[folder + name]}
    if not {"npm", "github-actions", "custom.regex", "custom.jsonata"} <= result.keys():
        raise ValueError("incomplete manager index")
    return result, checks


def compiled():
    """The version of OSV-Scalibr and the folders of it that the WebAssembly links, as Go resolves them for the target
    of `build.sh`. Go downloads the modules it lacks, checks them against `go.sum` and runs none."""
    version = "{{with .Replace}}{{.Path}}@{{.Version}}{{else}}{{.Version}}{{end}}"
    shown = '{{with .Module}}{{if eq .Path "' + SCALIBR + '"}}' + version + " {{$.ImportPath}}{{end}}{{end}}"
    listed = subprocess.run(
        ["go", "list", "-deps", "-f", shown, "."], cwd=HERE.parent / "scalibr", check=True, stdout=subprocess.PIPE,
        text=True, env={**os.environ, "GOOS": "wasip1", "GOARCH": "wasm", "CGO_ENABLED": "0"}).stdout.split()
    [version] = set(listed[::2])
    return version, {path.removeprefix(SCALIBR + "/") for path in listed[1::2]}


def extractors(archive, pin, linked):
    """Every reader of files, so that a new one is seen, and the other packages that the WebAssembly links."""
    def folder_of(path):
        if path.suffix != ".go" or path.name.endswith("_test.go") or "testdata" in path.parts:
            return None
        return str(path.parent) if str(path.parent) in linked or path.is_relative_to(READERS) else None

    groups = fingerprints(archive, f'osv-scalibr-{pin["version"]}/', folder_of)
    if not {f"{READERS}/language/javascript/{name}" for name in ("pnpmlock", "yarnlock", "bunlock")} <= groups.keys():
        raise ValueError("missing Scalibr filesystem readers")
    return groups


def differences(old, new):
    """Distinguish a changed selector from a changed reader even when both retain the same name."""
    for key in sorted(old.keys() | new.keys()):
        if key not in old:
            yield key, "new"
        elif key not in new:
            yield key, "removed"
        elif old[key] != new[key]:
            if isinstance(old[key], dict) and isinstance(new[key], dict):
                fields = sorted(old[key].keys() | new[key].keys())
                yield key, "changed " + ", ".join(k for k in fields if old[key].get(k) != new[key].get(k))
            else:
                yield key, "changed implementation"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("renovate", type=Path, help="the npm package")
    parser.add_argument("renovate_source", type=Path, help="the sources of its tag")
    parser.add_argument("scalibr", type=Path, help="the sources of the pinned revision")
    parser.add_argument("--write", action="store_true", help="record manager metadata and reader hashes for the reviewed pins")
    args = parser.parse_args()
    pins = json.loads(PINS.read_text())
    renovate, scalibr = pins["renovate"], pins["scalibr"]
    for archive, pin in (
            (args.renovate, renovate), (args.renovate_source, renovate["source"]), (args.scalibr, scalibr)):
        with archive.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pin["sha256"]:
                raise ValueError(f'{archive} is not the archive of {pin["url"]}')
    version, linked = compiled()
    # Go names a commit that has no tag by its time and the first twelve digits of its hash.
    apart = version != f'v{scalibr["version"]}' and not version.endswith(f'-{scalibr["version"][:12]}')
    if apart:
        print("scalibr pin", scalibr["version"], "is not what Mercury compiles,", version)
    rows, checks = managers(args.renovate, args.renovate_source, renovate)
    sources = {"renovate": checks, "scalibr": extractors(args.scalibr, scalibr, linked)}
    diff = False
    for target, data in ((MANAGERS, rows), (BASELINE, sources)):
        previous = json.loads(target.read_text()) if target.exists() else {}
        for group in sources if target == BASELINE else [None]:
            old, new = (previous.get(group, {}), data[group]) if group else (previous, data)
            for key, change in differences(old, new):
                diff = True
                print(group or "managers", key, change)
        if args.write and not apart:
            target.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    print(len(rows), "managers,", len(sources["scalibr"]), "Scalibr source directories,", len(linked),
          "compiled into Mercury")
    return int(apart or diff and not args.write)


if __name__ == "__main__":
    sys.exit(main())
