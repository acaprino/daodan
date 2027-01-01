"""Inventory two *data* archives. Never load a provider, its JS, Go, templates or presets."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from daodan.core.languages import _treesitter  # noqa: E402

PINS = HERE / "sources.json"
MANAGERS = HERE.parent / "src/managers.json"
BASELINE = HERE / "readers.json"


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


def managers(archive, pin):
    parser, _ = _treesitter.get_parser("javascript")
    if parser is None:
        raise ValueError("JavaScript grammar required")
    root = "package/dist/modules/manager/"
    result, checks = {}, {}
    files = {}
    with tarfile.open(archive, "r|gz") as pkg:
        for member in pkg:
            if member.isfile() and (member.name in ("package/renovate-schema.json", "package/package.json")
                                    or member.name.startswith(root) and member.name.endswith(".js")):
                if member.name in files:
                    raise ValueError(f"duplicate archive entry {member.name}")
                files[member.name] = pkg.extractfile(member).read()
    schema = json.loads(files["package/renovate-schema.json"])
    meta = json.loads(files["package/package.json"])
    if (meta["name"], meta["license"], meta["version"], schema["x-renovate-version"]) != (
            "renovate", pin["license"], pin["version"], pin["version"]):
        raise ValueError("unexpected Renovate identity, version or license")
    for folder in ("", "custom/"):
        for name in registered(parser, files[root + folder + "api.js"]):
            key = "custom." + name if folder else name
            if key in result:
                raise ValueError(f"duplicate manager {key}")
            path = root + folder + name + "/"
            source = files[path + "index.js"]
            patterns = [] if folder else schema["definitions"][name]["default"].get("managerFilePatterns", [])
            result[key] = {"categories": categories(parser, source), "automatic": bool(patterns)}
            # Fingerprint source and upstream defaults for review. Mercury owns the actual file selectors.
            checks[key] = {"defaults": digest(json.dumps(patterns).encode()),
                           "implementation": digest(json.dumps(sorted(
                               (file[len(path):], digest(content))
                               for file, content in files.items() if file.startswith(path))).encode())}
    if not {"npm", "github-actions", "custom.regex", "custom.jsonata"} <= result.keys():
        raise ValueError("incomplete manager index")
    return result, checks


def extractors(archive, pin):
    groups = {}
    root = f'osv-scalibr-{pin["version"]}/extractor/filesystem/'
    # Read once, without extracting anything from this upstream archive to disk.
    with tarfile.open(archive, "r|gz") as pkg:
        for member in pkg:
            if not member.isfile() or not member.name.startswith(root):
                continue
            path = PurePosixPath(member.name[len(root):])
            if path.suffix != ".go" or path.name.endswith("_test.go") or "testdata" in path.parts:
                continue
            groups.setdefault(str(path.parent), {})[path.name] = digest(pkg.extractfile(member).read())
    if not {"language/javascript/pnpmlock", "language/javascript/yarnlock", "language/javascript/bunlock"} <= groups.keys():
        raise ValueError("missing Scalibr filesystem readers")
    return {path: digest(json.dumps(files, sort_keys=True).encode()) for path, files in groups.items()}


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
    parser.add_argument("renovate", type=Path)
    parser.add_argument("scalibr", type=Path)
    parser.add_argument("--write", action="store_true", help="record manager metadata and reader hashes for the reviewed pins")
    args = parser.parse_args()
    pins = json.loads(PINS.read_text())
    for name in ("renovate", "scalibr"):
        with getattr(args, name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pins[name]["sha256"]:
                raise ValueError(f"unverified {name} archive")
    rows, checks = managers(args.renovate, pins["renovate"])
    sources = {"renovate": checks, "scalibr": extractors(args.scalibr, pins["scalibr"])}
    diff = False
    for target, data in ((MANAGERS, rows), (BASELINE, sources)):
        previous = json.loads(target.read_text()) if target.exists() else {}
        for group in sources if target == BASELINE else [None]:
            old, new = (previous.get(group, {}), data[group]) if group else (previous, data)
            for key, change in differences(old, new):
                diff = True
                print(group or "managers", key, change)
        if args.write:
            target.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    print(len(rows), "managers,", len(sources["scalibr"]), "Scalibr source directories")
    return int(diff and not args.write)


if __name__ == "__main__":
    sys.exit(main())
