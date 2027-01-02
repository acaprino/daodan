"""The comparison of Mercury's upstream sources (`mercury/upstream/refresh.py`)."""
from io import BytesIO
import json
from tarfile import TarInfo, open as tar_open

from mercury.upstream import refresh


def test_upstream_changes_separate_reader_code_from_manager_defaults(tmp_path):
    """The pinned review tool parses metadata. Neither changing file is loaded as program code."""
    def snapshot(pattern, implementation):
        archive = tmp_path / "example.tgz"
        pin = {"version": "1", "license": "test"}
        root = "package/dist/modules/manager/"
        files = {
            "package/package.json": json.dumps({"name": "renovate", **pin}),
            "package/renovate-schema.json": json.dumps({"x-renovate-version": "1", "definitions": {
                name: {"default": {"managerFilePatterns": [pattern] if name == "npm" else []}}
                for name in ("npm", "github-actions")}}),
            root + "api.js": 'api.set("npm", a); api.set("github-actions", b);',
            root + "custom/api.js": 'api.set("regex", a); api.set("jsonata", b);',
            root + "npm/extract.js": implementation,
        }
        for name in ("npm", "github-actions", "custom/regex", "custom/jsonata"):
            files[root + name + "/index.js"] = 'const categories = ["js"]; throw Error("must never run");'
        with tar_open(archive, "w:gz") as pkg:
            for name, content in files.items():
                member = TarInfo(name)
                member.size = len(content.encode())
                pkg.addfile(member, BytesIO(content.encode()))
        return refresh.managers(archive, pin)

    rows, first = snapshot("package.json", "old()")
    assert rows["npm"] == {"automatic": True, "categories": ["js"]}
    same, changed = snapshot("package.json", "newReader()")
    assert rows == same
    assert {name for name in first if first[name] != changed[name]} == {"npm"}
    assert list(refresh.differences(first, changed)) == [("npm", "changed implementation")]
    assert first["npm"]["defaults"] == changed["npm"]["defaults"]
    _, renamed = snapshot("new.json", "newReader()")
    assert list(refresh.differences(changed, renamed)) == [("npm", "changed defaults")]
    assert renamed["npm"]["defaults"] != changed["npm"]["defaults"]
    assert renamed["npm"]["implementation"] == changed["npm"]["implementation"]


def test_scalibr_change_is_local_to_its_reader_directory(tmp_path):
    def scan_reader(content):
        archive = tmp_path / "scalibr.tgz"
        with tar_open(archive, "w:gz") as pkg:
            for name in ("pnpmlock", "yarnlock", "bunlock"):
                source = content if name == "pnpmlock" else b"unchanged"
                item = TarInfo(f"osv-scalibr-abc/extractor/filesystem/language/javascript/{name}/reader.go")
                item.size = len(source)
                pkg.addfile(item, BytesIO(source))
        return refresh.extractors(archive, {"version": "abc"})

    old, new = scan_reader(b"old"), scan_reader(b"changed")
    assert old.keys() == new.keys()
    assert [key for key in old if old[key] != new[key]] == ["language/javascript/pnpmlock"]
