"""The comparison of Mercury's upstream sources (`mercury/upstream/refresh.py`): what it reports and what it leaves out.

The archives are small ones of invented releases, and `compiled` answers in the place of Go.
"""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from tarfile import TarInfo, open as tar_open

import pytest

from mercury.upstream import refresh

REVISION = "a1b2c3d4e5f6" + "0" * 28
COMPILED = "v0.5.5-0.20261231040656-a1b2c3d4e5f6"
JAVASCRIPT = "extractor/filesystem/language/javascript"
LINKED = {f"{JAVASCRIPT}/bunlock", "internal/npmformat"}
DIST, MANAGER = "package/dist/modules/manager", "lib/modules/manager"

PACKAGE = {
    "package/package.json": '{"name": "renovate", "license": "AGPL-3.0-only", "version": "1.2.3"}',
    f"{DIST}/api.js": 'api.set("npm", npm);\napi.set("github-actions", actions);\n',
    f"{DIST}/npm/index.js": 'const categories = ["js"]; throw Error("must never run");\n',
    f"{DIST}/github-actions/index.js": 'const categories = ["ci"];\n',
    f"{DIST}/custom/api.js": 'api.set("regex", regex);\napi.set("jsonata", jsonata);\n',
    f"{DIST}/custom/regex/index.js": "",
    f"{DIST}/custom/jsonata/index.js": "",
}
SOURCE = {f"{MANAGER}/{name}": name for name in (
    "api.ts", "npm/index.ts", "npm/extract/index.ts", "npm/extract/index.spec.ts", "npm/__fixtures__/lock.ts",
    "github-actions/index.ts", "custom/utils.ts", "custom/regex/index.ts", "custom/jsonata/index.ts")}
SCALIBR = {name: name for name in (
    f"{JAVASCRIPT}/pnpmlock/pnpmlock.go", f"{JAVASCRIPT}/yarnlock/yarnlock.go", f"{JAVASCRIPT}/bunlock/bunlock.go",
    f"{JAVASCRIPT}/bunlock/bunlock_test.go", f"{JAVASCRIPT}/bunlock/testdata/main.go", "internal/npmformat/format.go",
    "detector/detector.go")}


@pytest.fixture
def review(tmp_path, monkeypatch, capsys):
    """Run the comparison with some files changed: its exit code and the lines it printed."""
    for name, file in (("PINS", "sources.json"), ("MANAGERS", "managers.json"), ("BASELINE", "readers.json")):
        monkeypatch.setattr(refresh, name, tmp_path / file)

    def archive(name, root, files, changed):
        with tar_open(tmp_path / name, "w:gz") as tar:
            for path, text in files.items():
                data = (text + "\n// changed\n" * (path in changed)).encode()
                member = TarInfo(root + path)
                member.size = len(data)
                tar.addfile(member, BytesIO(data))
        return {"url": "https://example.test", "sha256": hashlib.sha256((tmp_path / name).read_bytes()).hexdigest()}

    def run(*options, changed=(), default="package.json", pin=REVISION, compiled=COMPILED):
        schema = {"x-renovate-version": "1.2.3", "definitions": {
            "npm": {"default": {"managerFilePatterns": [default]}}, "github-actions": {"default": {}}}}
        package = archive("renovate.tgz", "", {**PACKAGE, "package/renovate-schema.json": json.dumps(schema)}, changed)
        source = archive("source.tar.gz", "renovate-1.2.3/", SOURCE, changed)
        scalibr = archive("scalibr.tar.gz", f"osv-scalibr-{pin}/", SCALIBR, changed)
        refresh.PINS.write_text(json.dumps({
            "renovate": {"version": "1.2.3", "license": "AGPL-3.0-only", **package, "source": source},
            "scalibr": {"version": pin, **scalibr}}))
        monkeypatch.setattr(refresh, "compiled", lambda: (compiled, LINKED))
        monkeypatch.setattr(sys, "argv", ["refresh.py", *(
            str(tmp_path / name) for name in ("renovate.tgz", "source.tar.gz", "scalibr.tar.gz")), *options])
        code = refresh.main()
        *changes, _ = capsys.readouterr().out.splitlines()
        return code, changes

    return run


def test_a_change_in_what_mercury_links_or_reviews_is_reported(review):
    assert review("--write")[0] == 0 and review() == (0, [])
    assert json.loads(refresh.MANAGERS.read_text()) == {
        "custom.jsonata": {"automatic": False, "categories": []},
        "custom.regex": {"automatic": False, "categories": []},
        "github-actions": {"automatic": False, "categories": ["ci"]},
        "npm": {"automatic": True, "categories": ["js"]}}
    assert review(changed={"internal/npmformat/format.go"}) == (
        1, ["scalibr internal/npmformat changed implementation"])
    assert review(changed={f"{JAVASCRIPT}/yarnlock/yarnlock.go"}) == (
        1, [f"scalibr {JAVASCRIPT}/yarnlock changed implementation"])
    assert review(changed={f"{MANAGER}/npm/extract/index.ts", f"{MANAGER}/custom/regex/index.ts"}) == (
        1, ["renovate custom.regex changed implementation", "renovate npm changed implementation"])
    assert review(default="npm.json") == (1, ["renovate npm changed defaults"])


@pytest.mark.parametrize("path", [
    "detector/detector.go",  # a package that Mercury does not link
    f"{JAVASCRIPT}/bunlock/bunlock_test.go", f"{JAVASCRIPT}/bunlock/testdata/main.go",
    f"{MANAGER}/npm/extract/index.spec.ts", f"{MANAGER}/npm/__fixtures__/lock.ts",
    f"{DIST}/npm/index.js",  # compiled by another bundler, with the same categories
])
def test_a_change_that_no_reader_of_mercury_runs_is_not_reported(review, path):
    review("--write")
    assert review(changed={path}) == (0, [])


def test_a_pin_that_mercury_does_not_compile_is_reported_and_never_recorded(review):
    review("--write")
    recorded = refresh.BASELINE.read_bytes()
    other, changed = "f" * 40, {"internal/npmformat/format.go"}
    apart = f"scalibr pin {other} is not what Mercury compiles, {COMPILED}"
    assert review(pin=other) == (1, [apart])
    assert review("--write", pin=other, changed=changed) == (
        1, [apart, "scalibr internal/npmformat changed implementation"])
    assert refresh.BASELINE.read_bytes() == recorded


@pytest.mark.skipif(shutil.which("go") is None, reason="Go is not installed")
def test_go_names_the_copy_that_replaces_the_module(tmp_path, monkeypatch):
    """A `replace` compiles other code under the same version, which the pin does not name."""
    for file, text in {
            "scalibr/go.mod": f"module shop\n\ngo 1.21\n\nrequire {refresh.SCALIBR} v1.0.0\n\nreplace {refresh.SCALIBR} => ./fork\n",
            "scalibr/main.go": f'package main\n\nimport _ "{refresh.SCALIBR}/orders"\n\nfunc main() {{}}\n',
            "scalibr/fork/go.mod": f"module {refresh.SCALIBR}\n", "scalibr/fork/orders/orders.go": "package orders\n"}.items():
        (tmp_path / file).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / file).write_text(text)
    monkeypatch.setattr(refresh, "HERE", tmp_path / "upstream")
    for name, value in (("GOFLAGS", "-mod=mod"), ("GOPROXY", "off"), ("GOTOOLCHAIN", "local")):
        monkeypatch.setenv(name, value)
    assert refresh.compiled() == ("./fork@", {"orders"})


def test_a_release_is_named_by_its_tag(review):
    assert review("--write", pin="0.6.0", compiled="v0.6.0")[0] == 0
    assert review(pin="0.6.0", compiled="v0.6.1")[0] == 1


def test_the_committed_pin_is_the_revision_of_the_go_module():
    mercury = Path(refresh.__file__).parents[1]
    pin = json.loads((mercury / "upstream/sources.json").read_text())["scalibr"]["version"]
    module = (mercury / "scalibr/go.mod").read_text()
    assert f"-{pin[:12]}\n" in module or f"{refresh.SCALIBR} v{pin}\n" in module
